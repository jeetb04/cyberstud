from datetime import datetime, date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import (
    CTFChallenge,
    CTFSubmission,
    User,
    UserBadge,
    UserPathProgress,
    UserSkill,
)
from app.routes.auth import get_current_user

router = APIRouter(prefix="/gamification", tags=["gamification"])


# ── Constants ───────────────────────────────────────────────────────────────

RANK_THRESHOLDS = [
    (0, "Script Kiddie"),
    (200, "Apprentice"),
    (500, "Hacker"),
    (1000, "Pro Hacker"),
    (2000, "Elite Hacker"),
    (3500, "Master"),
    (5000, "Guru"),
    (8000, "Legend"),
    (12000, "Omniscient"),
]

BADGE_DEFINITIONS = [
    {"name": "First Blood", "description": "Solve your first challenge", "icon": "drop"},
    {"name": "Streak Master", "description": "Maintain a 7-day solve streak", "icon": "fire"},
    {"name": "Web Warrior", "description": "Solve 5 web challenges", "icon": "globe"},
    {"name": "Crypto King", "description": "Solve 5 crypto challenges", "icon": "lock"},
    {"name": "Pwn Lord", "description": "Solve 5 pwn challenges", "icon": "skull"},
    {"name": "Network Ninja", "description": "Solve 5 network challenges", "icon": "wifi"},
    {"name": "Centurion", "description": "Earn 1000 XP", "icon": "star"},
    {"name": "Elite", "description": "Earn 5000 XP", "icon": "crown"},
    {"name": "Speed Demon", "description": "Solve 3 challenges in one day", "icon": "lightning"},
    {"name": "Perfectionist", "description": "Solve all challenges in a category", "icon": "check"},
    {"name": "Path Master", "description": "Complete your first learning path", "icon": "trophy"},
    {"name": "Scholar", "description": "Complete 3 learning paths", "icon": "scroll"},
]

CATEGORY_BADGE_MAP = {
    "web": "Web Warrior",
    "crypto": "Crypto King",
    "pwn": "Pwn Lord",
    "network": "Network Ninja",
}


# ── Schemas ─────────────────────────────────────────────────────────────────

class BadgeOut(BaseModel):
    badge_name: str
    badge_icon: Optional[str] = None
    badge_description: Optional[str] = None
    earned_at: datetime

    class Config:
        from_attributes = True


class SkillOut(BaseModel):
    category: str
    score: int
    challenges_solved: int

    class Config:
        from_attributes = True


class ProfileResponse(BaseModel):
    xp: int
    rank: str
    streak_days: int
    badges: List[BadgeOut]
    skill_scores: List[SkillOut]


class BadgeDefinitionOut(BaseModel):
    name: str
    description: str
    icon: str


class CheckBadgesResponse(BaseModel):
    newly_awarded: List[str]


# ── Helper Functions (exported for ctf.py) ──────────────────────────────────

def _calculate_rank(xp: int) -> str:
    """Determine rank based on XP using RANK_THRESHOLDS."""
    rank = "Script Kiddie"
    for threshold, title in RANK_THRESHOLDS:
        if xp >= threshold:
            rank = title
        else:
            break
    return rank


def award_xp(db: Session, user: User, points: int) -> None:
    """Add XP to user and recalculate rank."""
    user.xp = (user.xp or 0) + points
    user.rank = _calculate_rank(user.xp)
    db.commit()


def update_streak(db: Session, user: User) -> None:
    """Update the user's daily solve streak."""
    today = date.today()

    if user.last_active is not None:
        last_date = user.last_active.date()
        if last_date == today:
            return  # same day — no-op
        elif (today - last_date).days == 1:
            user.streak_days = (user.streak_days or 0) + 1
        else:
            user.streak_days = 1
    else:
        user.streak_days = 1

    user.last_active = datetime.utcnow()
    db.commit()


def update_skill(db: Session, user: User, category: str, points: int) -> None:
    """Find or create a UserSkill row and increment score + challenges_solved."""
    skill = (
        db.query(UserSkill)
        .filter(UserSkill.user_id == user.id, UserSkill.category == category)
        .first()
    )
    if skill is None:
        skill = UserSkill(
            user_id=user.id,
            category=category,
            score=0,
            challenges_solved=0,
        )
        db.add(skill)

    skill.score += points
    skill.challenges_solved += 1
    skill.last_updated = datetime.utcnow()
    db.commit()


def _user_has_badge(db: Session, user_id: int, badge_name: str) -> bool:
    return (
        db.query(UserBadge)
        .filter(UserBadge.user_id == user_id, UserBadge.badge_name == badge_name)
        .first()
    ) is not None


def _award_badge(db: Session, user_id: int, badge_name: str) -> None:
    """Insert a new UserBadge row from BADGE_DEFINITIONS."""
    defn = next((b for b in BADGE_DEFINITIONS if b["name"] == badge_name), None)
    if defn is None:
        return
    badge = UserBadge(
        user_id=user_id,
        badge_name=badge_name,
        badge_icon=defn["icon"],
        badge_description=defn["description"],
    )
    db.add(badge)


def _correct_submission_count(db: Session, user_id: int) -> int:
    return (
        db.query(func.count(func.distinct(CTFSubmission.challenge_id)))
        .filter(CTFSubmission.user_id == user_id, CTFSubmission.is_correct == True)
        .scalar()
    ) or 0


def _correct_category_count(db: Session, user_id: int, category: str) -> int:
    return (
        db.query(func.count(func.distinct(CTFSubmission.challenge_id)))
        .join(CTFChallenge, CTFChallenge.id == CTFSubmission.challenge_id)
        .filter(
            CTFSubmission.user_id == user_id,
            CTFSubmission.is_correct == True,
            CTFChallenge.category == category,
        )
        .scalar()
    ) or 0


def _correct_today_count(db: Session, user_id: int) -> int:
    today_start = datetime.combine(date.today(), datetime.min.time())
    tomorrow_start = datetime.combine(date.today(), datetime.max.time())
    return (
        db.query(func.count(func.distinct(CTFSubmission.challenge_id)))
        .filter(
            CTFSubmission.user_id == user_id,
            CTFSubmission.is_correct == True,
            CTFSubmission.submitted_at >= today_start,
            CTFSubmission.submitted_at <= tomorrow_start,
        )
        .scalar()
    ) or 0


def _check_perfectionist(db: Session, user_id: int) -> bool:
    """Return True if the user has solved ALL challenges in at least one category."""
    categories = db.query(func.distinct(CTFChallenge.category)).all()
    for (category,) in categories:
        total = db.query(func.count(CTFChallenge.id)).filter(
            CTFChallenge.category == category
        ).scalar() or 0
        if total == 0:
            continue
        solved = _correct_category_count(db, user_id, category)
        if solved >= total:
            return True
    return False


def check_and_award_badges(db: Session, user: User) -> List[str]:
    """Check all badge conditions and award any the user doesn't yet have.

    Returns a list of newly awarded badge names.
    """
    newly_awarded: List[str] = []

    def _try_award(badge_name: str) -> None:
        if not _user_has_badge(db, user.id, badge_name):
            _award_badge(db, user.id, badge_name)
            newly_awarded.append(badge_name)

    # First Blood
    if _correct_submission_count(db, user.id) >= 1:
        _try_award("First Blood")

    # Streak Master
    if (user.streak_days or 0) >= 7:
        _try_award("Streak Master")

    # Category badges
    for category, badge_name in CATEGORY_BADGE_MAP.items():
        if _correct_category_count(db, user.id, category) >= 5:
            _try_award(badge_name)

    # XP badges
    if (user.xp or 0) >= 1000:
        _try_award("Centurion")
    if (user.xp or 0) >= 5000:
        _try_award("Elite")

    # Speed Demon
    if _correct_today_count(db, user.id) >= 3:
        _try_award("Speed Demon")

    # Perfectionist
    if _check_perfectionist(db, user.id):
        _try_award("Perfectionist")

    # Learning-path completion badges
    completed_paths = (
        db.query(func.count(UserPathProgress.id))
        .filter(
            UserPathProgress.user_id == user.id,
            UserPathProgress.completed_at.isnot(None),
        )
        .scalar()
    ) or 0
    if completed_paths >= 1:
        _try_award("Path Master")
    if completed_paths >= 3:
        _try_award("Scholar")

    if newly_awarded:
        db.commit()

    return newly_awarded


# ── Routes ──────────────────────────────────────────────────────────────────

@router.get("/profile", response_model=ProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    badges = (
        db.query(UserBadge)
        .filter(UserBadge.user_id == current_user.id)
        .all()
    )
    skills = (
        db.query(UserSkill)
        .filter(UserSkill.user_id == current_user.id)
        .all()
    )
    return ProfileResponse(
        xp=current_user.xp or 0,
        rank=current_user.rank or "Script Kiddie",
        streak_days=current_user.streak_days or 0,
        badges=[
            BadgeOut(
                badge_name=b.badge_name,
                badge_icon=b.badge_icon,
                badge_description=b.badge_description,
                earned_at=b.earned_at,
            )
            for b in badges
        ],
        skill_scores=[
            SkillOut(
                category=s.category,
                score=s.score,
                challenges_solved=s.challenges_solved,
            )
            for s in skills
        ],
    )


@router.get("/badges", response_model=List[BadgeDefinitionOut])
def list_badges():
    return [
        BadgeDefinitionOut(name=b["name"], description=b["description"], icon=b["icon"])
        for b in BADGE_DEFINITIONS
    ]


@router.post("/check-badges", response_model=CheckBadgesResponse)
def check_badges(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    newly_awarded = check_and_award_badges(db, current_user)
    return CheckBadgesResponse(newly_awarded=newly_awarded)
