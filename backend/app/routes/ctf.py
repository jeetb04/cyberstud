from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import CTFChallenge, CTFSubmission, User
from app.routes.auth import get_current_user
from app.routes.gamification import award_xp, update_streak, update_skill, check_and_award_badges

router = APIRouter(prefix="/ctf", tags=["ctf"])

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


class SubmitFlagRequest(BaseModel):
    challenge_id: int
    flag: str


class SubmitFlagResponse(BaseModel):
    correct: bool
    message: str
    points_awarded: int
    badges_earned: list[str] = []
    new_xp: int = 0
    new_rank: str = ""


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
    challenges = db.query(CTFChallenge).order_by(CTFChallenge.difficulty, CTFChallenge.id).all()
    return challenges


@router.post("/start")
def start_challenge(
    req: StartChallengeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    challenge = db.query(CTFChallenge).filter(CTFChallenge.id == req.challenge_id).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")
    return {"message": f"Challenge '{challenge.title}' started", "challenge_id": challenge.id}


@router.post("/submit-flag", response_model=SubmitFlagResponse)
def submit_flag(
    req: SubmitFlagRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    challenge = db.query(CTFChallenge).filter(CTFChallenge.id == req.challenge_id).first()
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

    is_correct = req.flag.strip() == challenge.flag
    points_awarded = 0

    # Record submission
    submission = CTFSubmission(
        user_id=current_user.id,
        challenge_id=challenge.id,
        submitted_flag=req.flag.strip(),
        is_correct=is_correct,
    )
    db.add(submission)
    db.commit()

    if is_correct and existing_correct:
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

        return SubmitFlagResponse(
            correct=True,
            message=f"Correct! You earned {points_awarded} points.",
            points_awarded=points_awarded,
            badges_earned=new_badges,
            new_xp=current_user.xp,
            new_rank=current_user.rank,
        )
    else:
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
