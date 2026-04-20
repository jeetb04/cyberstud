import hmac
import re
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_db
from app.models.models import CTFChallenge, CTFSubmission, SolveEvent, User
from app.routes.auth import get_current_user
from app.routes.community import post_discord
from app.routes.gamification import award_xp, update_streak, update_skill, check_and_award_badges
from app.services.audit import log_event
from app.services.path_progress import recompute_path_progress

PATH_COMPLETION_BONUS_XP = 200

router = APIRouter(prefix="/ctf", tags=["ctf"])
limiter = Limiter(key_func=get_remote_address)

DIFFICULTY_POINTS = {"L1": 100, "L2": 200, "L3": 300}


# ── Schemas ──────────────────────────────────────────────────────────────────

class ChallengeListItem(BaseModel):
    id: int
    title: str
    description: str
    difficulty: str
    points: int
    category: str
    is_ai_generated: bool
    created_at: datetime
    mitre_attack_id: str | None = None
    owasp_category: str | None = None
    tags: str | None = None

    class Config:
        from_attributes = True


# Flag input policy:
#   * Total length capped at 256 chars to prevent log-injection / oversized-payload abuse.
#   * Restricted to printable ASCII so hostile binaries / control chars
#     (newlines that break log lines, NUL that truncates strings, ANSI
#     escapes that poison terminal-tail viewing) are rejected at the edge.
#   * The challenge.flag itself is validated by the AI Council Designer's
#     governance step — this is just hardening the user-supplied side.
_FLAG_REGEX = re.compile(r"^[\x21-\x7E]{1,256}$")


class SubmitFlagRequest(BaseModel):
    challenge_id: int = Field(..., gt=0)
    flag: str = Field(..., min_length=1, max_length=256)

    @field_validator("flag")
    @classmethod
    def _validate_flag(cls, v: str) -> str:
        v = v.strip()
        if not _FLAG_REGEX.match(v):
            raise ValueError("flag contains disallowed characters")
        return v


class SubmitFlagResponse(BaseModel):
    correct: bool
    message: str
    points_awarded: int
    badges_earned: list[str] = []
    new_xp: int = 0
    new_rank: str = ""
    # Learning-path progression hooks
    paths_advanced: list[str] = []      # path names whose pointer moved forward
    paths_completed: list[str] = []     # path names that just transitioned to complete
    bonus_xp: int = 0                   # extra XP from path completion bonuses


class ScoreboardEntry(BaseModel):
    user_id: int
    username: str
    total_score: int
    challenges_solved: int


class StartChallengeRequest(BaseModel):
    challenge_id: int


# ── Routes ───────────────────────────────────────────────────────────────────

@router.get("/list", response_model=List[ChallengeListItem])
def list_challenges(db: Session = Depends(get_db)):
    # Only published challenges are visible to learners — drafts/rejected/quarantined are hidden.
    challenges = (
        db.query(CTFChallenge)
        .filter(CTFChallenge.state == "published")
        .order_by(CTFChallenge.difficulty, CTFChallenge.id)
        .all()
    )
    return challenges


@router.post("/start")
@limiter.limit("30/minute")
def start_challenge(
    req: StartChallengeRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    challenge = (
        db.query(CTFChallenge)
        .filter(CTFChallenge.id == req.challenge_id, CTFChallenge.state == "published")
        .first()
    )
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")
    return {"message": f"Challenge '{challenge.title}' started", "challenge_id": challenge.id}


@router.post("/submit-flag", response_model=SubmitFlagResponse)
@limiter.limit("20/minute")
def submit_flag(
    req: SubmitFlagRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    challenge = (
        db.query(CTFChallenge)
        .filter(CTFChallenge.id == req.challenge_id, CTFChallenge.state == "published")
        .first()
    )
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")

    # Check if user already solved this challenge
    existing_correct = (
        db.query(CTFSubmission)
        .filter(
            CTFSubmission.user_id == current_user.id,
            CTFSubmission.challenge_id == challenge.id,
            CTFSubmission.is_correct == True,
        )
        .first()
    )

    # Constant-time comparison: prevents timing side-channel that could leak
    # the flag byte-by-byte when high-resolution timing is observable.
    submitted = req.flag  # already stripped + validated by pydantic
    is_correct = hmac.compare_digest(
        submitted.encode("utf-8"),
        (challenge.flag or "").encode("utf-8"),
    )
    points_awarded = 0

    # Record submission. We store the LITERAL submitted flag for audit but
    # never log it at INFO/WARN level — incorrect-flag attempts are written
    # only via log_event() which goes to the audit table, not stdout.
    submission = CTFSubmission(
        user_id=current_user.id,
        challenge_id=challenge.id,
        submitted_flag=submitted[:255],  # column cap
        is_correct=is_correct,
    )
    db.add(submission)
    db.commit()

    if is_correct and existing_correct:
        log_event("flag_submit", user_id=current_user.id, username=current_user.username,
                  detail=f"duplicate correct for challenge {challenge.id}", ip=request.client.host)
        return SubmitFlagResponse(
            correct=True,
            message="Correct flag, but you already solved this challenge.",
            points_awarded=0,
        )
    elif is_correct:
        points_awarded = challenge.points

        # Award XP, update streak, track skill
        award_xp(db, current_user, points_awarded)
        update_streak(db, current_user)
        update_skill(db, current_user, challenge.category, points_awarded)

        # Check and award badges
        new_badges = check_and_award_badges(db, current_user)

        # First-blood detection: any prior solver?
        prior_solver = (
            db.query(SolveEvent)
            .filter(SolveEvent.challenge_id == challenge.id)
            .first()
        )
        is_first_blood = prior_solver is None

        solve_event = SolveEvent(
            user_id=current_user.id,
            challenge_id=challenge.id,
            first_blood=is_first_blood,
            points_awarded=points_awarded,
        )
        db.add(solve_event)
        db.commit()

        # Advance any learning paths the user is enrolled in that include
        # this challenge. Newly-completed paths get a flat bonus + Discord
        # broadcast; advanced-but-not-completed paths just get the response
        # field populated for the UI.
        path_updates = recompute_path_progress(db, current_user.id, challenge.id)
        bonus_xp = 0
        paths_advanced: list[str] = []
        paths_completed: list[str] = []
        for upd in path_updates:
            if upd["advanced"]:
                paths_advanced.append(upd["path_name"])
            if upd["newly_completed"]:
                paths_completed.append(upd["path_name"])
                bonus_xp += PATH_COMPLETION_BONUS_XP
                award_xp(db, current_user, PATH_COMPLETION_BONUS_XP)
                post_discord(
                    f":trophy: **Path completed!** {current_user.username} finished "
                    f"**{upd['path_name']}** (+{PATH_COMPLETION_BONUS_XP} XP bonus)"
                )

        # Re-run badge check AFTER path completion so Path Master / Scholar
        # are caught in the same response.
        if paths_completed:
            new_badges = list(set(new_badges + check_and_award_badges(db, current_user)))

        if is_first_blood:
            post_discord(
                f":drop_of_blood: **First blood!** {current_user.username} solved "
                f"**{challenge.title}** (+{points_awarded} XP)"
            )
        else:
            post_discord(
                f":white_check_mark: {current_user.username} solved **{challenge.title}** "
                f"(+{points_awarded} XP)"
            )

        log_event("flag_correct", user_id=current_user.id, username=current_user.username,
                  detail=f"solved challenge {challenge.id} (+{points_awarded}xp) first_blood={is_first_blood} "
                         f"paths_advanced={len(paths_advanced)} paths_completed={len(paths_completed)}",
                  ip=request.client.host)
        return SubmitFlagResponse(
            correct=True,
            message=f"Correct! You earned {points_awarded} points.",
            points_awarded=points_awarded,
            badges_earned=new_badges,
            new_xp=current_user.xp,
            new_rank=current_user.rank,
            paths_advanced=paths_advanced,
            paths_completed=paths_completed,
            bonus_xp=bonus_xp,
        )
    else:
        log_event("flag_incorrect", user_id=current_user.id, username=current_user.username,
                  detail=f"wrong flag for challenge {challenge.id}", ip=request.client.host, success=False)
        return SubmitFlagResponse(
            correct=False,
            message="Incorrect flag. Try again!",
            points_awarded=0,
        )


@router.get("/scoreboard", response_model=List[ScoreboardEntry])
def scoreboard(db: Session = Depends(get_db)):
    # Aggregate scores: only count first correct submission per challenge per user
    results = (
        db.query(
            User.id.label("user_id"),
            User.username,
            func.coalesce(func.sum(CTFChallenge.points), 0).label("total_score"),
            func.count(CTFChallenge.id).label("challenges_solved"),
        )
        .join(CTFSubmission, CTFSubmission.user_id == User.id)
        .join(CTFChallenge, CTFChallenge.id == CTFSubmission.challenge_id)
        .filter(CTFSubmission.is_correct == True)
        .group_by(User.id, User.username, CTFSubmission.challenge_id)
    ).subquery()

    # Re-aggregate to get per-user totals (the subquery groups by challenge to deduplicate)
    from sqlalchemy import literal_column
    final = (
        db.query(
            results.c.user_id,
            results.c.username,
            func.sum(results.c.total_score).label("total_score"),
            func.count(results.c.user_id).label("challenges_solved"),
        )
        .group_by(results.c.user_id, results.c.username)
        .order_by(func.sum(results.c.total_score).desc())
        .all()
    )

    return [
        ScoreboardEntry(
            user_id=row.user_id,
            username=row.username,
            total_score=int(row.total_score),
            challenges_solved=int(row.challenges_solved),
        )
        for row in final
    ]
