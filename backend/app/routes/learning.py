from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_db
from app.models.models import (
    CTFChallenge,
    CTFSubmission,
    LearningPath,
    LearningPathChallenge,
    User,
    UserPathProgress,
)
from app.routes.auth import get_current_user
from app.services.solves import get_solved_challenge_ids

router = APIRouter(prefix="/learning", tags=["learning"])
limiter = Limiter(key_func=get_remote_address)


# ── Schemas ──────────────────────────────────────────────────────────────────


class LearningPathResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    difficulty: str
    category: str
    estimated_hours: Optional[int] = None
    icon: Optional[str] = None
    challenge_count: int = 0
    is_active: bool = True

    class Config:
        from_attributes = True


class PathDetailResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    difficulty: str
    category: str
    estimated_hours: Optional[int] = None
    icon: Optional[str] = None
    challenges: list
    user_progress: Optional[dict] = None

    class Config:
        from_attributes = True


class SkillRadarResponse(BaseModel):
    category: str
    score: float
    challenges_solved: int
    max_score: int = 100


class AdaptiveChallengeResponse(BaseModel):
    id: int
    title: str
    description: str
    difficulty: str
    points: int
    category: str
    recommended_reason: str

    class Config:
        from_attributes = True


class UserProgressResponse(BaseModel):
    total_xp: int
    rank: str
    streak_days: int
    challenges_solved: int
    total_challenges: int
    skill_radar: List[SkillRadarResponse]
    recommended_challenges: List[AdaptiveChallengeResponse]
    paths_in_progress: int
    paths_completed: int


class NextChallengeResponse(BaseModel):
    challenge_id: int
    order: int
    total: int
    title: str
    difficulty: str
    points: int
    category: str


class MyPathsEntry(BaseModel):
    path_id: int
    path_name: str
    icon: Optional[str] = None
    category: str
    difficulty: str
    solved_count: int
    total_challenges: int
    current_challenge_id: Optional[int] = None
    current_challenge_title: Optional[str] = None
    current_challenge_order: int
    completed_at: Optional[str] = None
    started_at: Optional[str] = None


# ── Seed Data ────────────────────────────────────────────────────────────────

SEED_PATHS = [
    LearningPathResponse(
        id=1,
        name="Web Security Fundamentals",
        description="Learn the basics of web application security including XSS, SQLi, and CSRF.",
        difficulty="beginner",
        category="web",
        estimated_hours=10,
        icon="globe",
        challenge_count=0,
        is_active=True,
    ),
    LearningPathResponse(
        id=2,
        name="Network Penetration Testing",
        description="Master network reconnaissance, scanning, and exploitation techniques.",
        difficulty="intermediate",
        category="network",
        estimated_hours=15,
        icon="wifi",
        challenge_count=0,
        is_active=True,
    ),
    LearningPathResponse(
        id=3,
        name="Cryptography Attacks",
        description="Explore classical and modern cryptographic attack vectors.",
        difficulty="intermediate",
        category="crypto",
        estimated_hours=12,
        icon="lock",
        challenge_count=0,
        is_active=True,
    ),
    LearningPathResponse(
        id=4,
        name="Binary Exploitation",
        description="Dive deep into buffer overflows, ROP chains, and shellcoding.",
        difficulty="advanced",
        category="pwn",
        estimated_hours=20,
        icon="cpu",
        challenge_count=0,
        is_active=True,
    ),
    LearningPathResponse(
        id=5,
        name="OWASP Top 10 Mastery",
        description="Understand and exploit the OWASP Top 10 vulnerabilities.",
        difficulty="beginner",
        category="web",
        estimated_hours=8,
        icon="shield",
        challenge_count=0,
        is_active=True,
    ),
    LearningPathResponse(
        id=6,
        name="Red Team Operations",
        description="Advanced adversary simulation and red team engagement strategies.",
        difficulty="advanced",
        category="misc",
        estimated_hours=25,
        icon="target",
        challenge_count=0,
        is_active=True,
    ),
    LearningPathResponse(
        id=7,
        name="AI Security & LLM Exploitation",
        description="Prompt injection, jailbreak chains, indirect injection, agent hijacking, and the OWASP LLM Top 10. The hottest 2026 cybersecurity specialization.",
        difficulty="intermediate",
        category="ai-security",
        estimated_hours=12,
        icon="brain",
        challenge_count=0,
        is_active=True,
    ),
]

SKILL_CATEGORIES = ["web", "pwn", "crypto", "forensics", "network", "recon", "misc", "ai-security"]

DIFFICULTY_LABELS = {"L1": "Beginner friendly", "L2": "Intermediate", "L3": "Advanced"}


# ── Helpers ──────────────────────────────────────────────────────────────────


def _get_adaptive_recommendations(
    db: Session, user_id: int, solved_ids: set
) -> List[AdaptiveChallengeResponse]:
    """Build adaptive challenge recommendations based on weakest categories."""

    # Solve rate per category
    category_stats: dict = {}
    for cat in SKILL_CATEGORIES:
        total = db.query(CTFChallenge).filter(CTFChallenge.category == cat).count()
        solved = (
            db.query(CTFSubmission.challenge_id)
            .join(CTFChallenge, CTFSubmission.challenge_id == CTFChallenge.id)
            .filter(
                CTFSubmission.user_id == user_id,
                CTFSubmission.is_correct == True,
                CTFChallenge.category == cat,
            )
            .distinct()
            .count()
        )
        category_stats[cat] = {"total": total, "solved": solved}

    # Sort categories by weakest first (lowest solve rate)
    sorted_cats = sorted(
        SKILL_CATEGORIES,
        key=lambda c: (
            category_stats[c]["solved"] / max(category_stats[c]["total"], 1)
        ),
    )

    # Determine target difficulty based on total solved count
    total_solved = len(solved_ids)
    if total_solved < 3:
        target_difficulty = "L1"
    elif total_solved < 8:
        target_difficulty = "L2"
    else:
        target_difficulty = "L3"

    difficulty_label = DIFFICULTY_LABELS.get(target_difficulty, "")

    recommendations: List[AdaptiveChallengeResponse] = []
    for cat in sorted_cats:
        if len(recommendations) >= 5:
            break

        unsolved = (
            db.query(CTFChallenge)
            .filter(
                CTFChallenge.category == cat,
                CTFChallenge.difficulty == target_difficulty,
                CTFChallenge.id.notin_(solved_ids) if solved_ids else True,
            )
            .limit(2)
            .all()
        )

        for ch in unsolved:
            if len(recommendations) >= 5:
                break
            recommendations.append(
                AdaptiveChallengeResponse(
                    id=ch.id,
                    title=ch.title,
                    description=ch.description,
                    difficulty=ch.difficulty,
                    points=ch.points,
                    category=ch.category,
                    recommended_reason=f"{difficulty_label} -- strengthen your {cat} skills",
                )
            )

    return recommendations


# ── Routes ───────────────────────────────────────────────────────────────────


@router.get("/paths", response_model=List[LearningPathResponse])
def list_learning_paths(db: Session = Depends(get_db)):
    """List all active learning paths. Falls back to seed data when the table is empty."""
    paths = (
        db.query(LearningPath)
        .filter(LearningPath.is_active == True)
        .order_by(LearningPath.order)
        .all()
    )

    if not paths:
        return SEED_PATHS

    result = []
    for p in paths:
        challenge_count = (
            db.query(func.count(LearningPathChallenge.id))
            .filter(LearningPathChallenge.path_id == p.id)
            .scalar()
        )
        result.append(
            LearningPathResponse(
                id=p.id,
                name=p.name,
                description=p.description,
                difficulty=p.difficulty,
                category=p.category,
                estimated_hours=p.estimated_hours,
                icon=p.icon,
                challenge_count=challenge_count,
                is_active=p.is_active,
            )
        )

    return result


@router.get("/paths/{path_id}", response_model=PathDetailResponse)
def get_learning_path(
    path_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get path detail with challenges and user progress."""
    path = db.query(LearningPath).filter(LearningPath.id == path_id).first()
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")

    # Get ordered challenges via join
    path_challenges = (
        db.query(LearningPathChallenge, CTFChallenge)
        .join(CTFChallenge, LearningPathChallenge.challenge_id == CTFChallenge.id)
        .filter(LearningPathChallenge.path_id == path_id)
        .order_by(LearningPathChallenge.order)
        .all()
    )

    solved_ids = get_solved_challenge_ids(db, current_user.id)

    challenges = []
    for lpc, ch in path_challenges:
        challenges.append(
            {
                "id": ch.id,
                "title": ch.title,
                "description": ch.description,
                "difficulty": ch.difficulty,
                "points": ch.points,
                "category": ch.category,
                "order": lpc.order,
                "solved": ch.id in solved_ids,
            }
        )

    # User progress for this path
    progress = (
        db.query(UserPathProgress)
        .filter(
            UserPathProgress.user_id == current_user.id,
            UserPathProgress.path_id == path_id,
        )
        .first()
    )

    user_progress = None
    if progress:
        solved_count = sum(1 for c in challenges if c["solved"])
        user_progress = {
            "started_at": progress.started_at.isoformat() if progress.started_at else None,
            "completed_at": progress.completed_at.isoformat() if progress.completed_at else None,
            "current_challenge_order": progress.current_challenge_order,
            "solved_count": solved_count,
            "total_challenges": len(challenges),
        }

    return PathDetailResponse(
        id=path.id,
        name=path.name,
        description=path.description,
        difficulty=path.difficulty,
        category=path.category,
        estimated_hours=path.estimated_hours,
        icon=path.icon,
        challenges=challenges,
        user_progress=user_progress,
    )


@router.post("/paths/{path_id}/start")
@limiter.limit("10/minute")
def start_learning_path(
    path_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Enroll current user in a learning path."""
    path = db.query(LearningPath).filter(LearningPath.id == path_id).first()
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")

    existing = (
        db.query(UserPathProgress)
        .filter(
            UserPathProgress.user_id == current_user.id,
            UserPathProgress.path_id == path_id,
        )
        .first()
    )
    if existing:
        return {"message": "Already enrolled"}

    progress = UserPathProgress(
        user_id=current_user.id,
        path_id=path_id,
        started_at=datetime.utcnow(),
        current_challenge_order=1,
    )
    db.add(progress)
    db.commit()
    db.refresh(progress)

    return {"message": "Successfully enrolled in learning path", "path_id": path_id}


@router.get(
    "/paths/{path_id}/next-challenge",
    response_model=NextChallengeResponse,
)
def get_next_challenge_in_path(
    path_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return the next challenge a learner should attempt for an enrolled path.

    "Next" = the first step whose challenge is not yet solved by this user.
    Falls back to `current_challenge_order` for the legacy case where the
    pointer was advanced past a step the user later un-solved (which never
    happens in the current schema but defensive).
    410 GONE if the path is already completed.
    404 if the path doesn't exist or the user isn't enrolled.
    """
    progress = (
        db.query(UserPathProgress)
        .filter(
            UserPathProgress.user_id == current_user.id,
            UserPathProgress.path_id == path_id,
        )
        .first()
    )
    if not progress:
        raise HTTPException(status_code=404, detail="Not enrolled in this path")
    if progress.completed_at is not None:
        raise HTTPException(status_code=410, detail="Path already completed")

    path_challenges = (
        db.query(LearningPathChallenge, CTFChallenge)
        .join(CTFChallenge, LearningPathChallenge.challenge_id == CTFChallenge.id)
        .filter(LearningPathChallenge.path_id == path_id)
        .order_by(LearningPathChallenge.order)
        .all()
    )
    if not path_challenges:
        raise HTTPException(status_code=404, detail="Path has no challenges")

    solved_ids = get_solved_challenge_ids(db, current_user.id)

    # Prefer the first unsolved step; fall back to current_challenge_order.
    chosen = None
    for lpc, ch in path_challenges:
        if ch.id not in solved_ids:
            chosen = (lpc, ch)
            break
    if chosen is None:
        # Edge: pointer says incomplete but every challenge is solved.
        # Use last step as the answer; the next solve will trigger completion.
        lpc, ch = path_challenges[-1]
        chosen = (lpc, ch)

    lpc, ch = chosen
    return NextChallengeResponse(
        challenge_id=ch.id,
        order=lpc.order,
        total=len(path_challenges),
        title=ch.title,
        difficulty=ch.difficulty,
        points=ch.points,
        category=ch.category,
    )


@router.get("/my-paths", response_model=List[MyPathsEntry])
def list_my_paths(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return all paths the user is enrolled in, with current progress and a
    pointer to the next challenge for the Dashboard "Continue Learning" UI.
    Includes both in-progress and completed paths; clients filter as needed.
    """
    progress_rows = (
        db.query(UserPathProgress, LearningPath)
        .join(LearningPath, UserPathProgress.path_id == LearningPath.id)
        .filter(UserPathProgress.user_id == current_user.id)
        .order_by(
            UserPathProgress.completed_at.is_(None).desc(),  # in-progress first
            UserPathProgress.started_at.desc(),
        )
        .all()
    )
    if not progress_rows:
        return []

    solved_ids = get_solved_challenge_ids(db, current_user.id)

    result: List[MyPathsEntry] = []
    for progress, path in progress_rows:
        lpcs = (
            db.query(LearningPathChallenge, CTFChallenge)
            .join(CTFChallenge, LearningPathChallenge.challenge_id == CTFChallenge.id)
            .filter(LearningPathChallenge.path_id == path.id)
            .order_by(LearningPathChallenge.order)
            .all()
        )
        total = len(lpcs)
        solved_count = sum(1 for _lpc, ch in lpcs if ch.id in solved_ids)

        # Find next unsolved (or None if all solved)
        next_id: Optional[int] = None
        next_title: Optional[str] = None
        for _lpc, ch in lpcs:
            if ch.id not in solved_ids:
                next_id = ch.id
                next_title = ch.title
                break

        result.append(
            MyPathsEntry(
                path_id=path.id,
                path_name=path.name,
                icon=path.icon,
                category=path.category,
                difficulty=path.difficulty,
                solved_count=solved_count,
                total_challenges=total,
                current_challenge_id=next_id,
                current_challenge_title=next_title,
                current_challenge_order=progress.current_challenge_order or 1,
                completed_at=progress.completed_at.isoformat() if progress.completed_at else None,
                started_at=progress.started_at.isoformat() if progress.started_at else None,
            )
        )
    return result


@router.get("/progress", response_model=UserProgressResponse)
def get_user_progress(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Comprehensive user progress with skill radar and adaptive recommendations."""

    solved_ids = get_solved_challenge_ids(db, current_user.id)
    total_challenges = db.query(func.count(CTFChallenge.id)).scalar()

    # Build skill radar
    skill_radar: List[SkillRadarResponse] = []
    for cat in SKILL_CATEGORIES:
        total_in_cat = (
            db.query(func.count(CTFChallenge.id))
            .filter(CTFChallenge.category == cat)
            .scalar()
        )
        solved_in_cat = (
            db.query(CTFSubmission.challenge_id)
            .join(CTFChallenge, CTFSubmission.challenge_id == CTFChallenge.id)
            .filter(
                CTFSubmission.user_id == current_user.id,
                CTFSubmission.is_correct == True,
                CTFChallenge.category == cat,
            )
            .distinct()
            .count()
        )
        score = (solved_in_cat / max(total_in_cat, 1)) * 100
        skill_radar.append(
            SkillRadarResponse(
                category=cat,
                score=round(score, 1),
                challenges_solved=solved_in_cat,
            )
        )

    # Adaptive recommendations
    recommended = _get_adaptive_recommendations(db, current_user.id, solved_ids)

    # Path progress counts
    paths_in_progress = (
        db.query(func.count(UserPathProgress.id))
        .filter(
            UserPathProgress.user_id == current_user.id,
            UserPathProgress.completed_at == None,
        )
        .scalar()
    )
    paths_completed = (
        db.query(func.count(UserPathProgress.id))
        .filter(
            UserPathProgress.user_id == current_user.id,
            UserPathProgress.completed_at != None,
        )
        .scalar()
    )

    return UserProgressResponse(
        total_xp=current_user.xp or 0,
        rank=current_user.rank or "Script Kiddie",
        streak_days=current_user.streak_days or 0,
        challenges_solved=len(solved_ids),
        total_challenges=total_challenges,
        skill_radar=skill_radar,
        recommended_challenges=recommended,
        paths_in_progress=paths_in_progress,
        paths_completed=paths_completed,
    )
