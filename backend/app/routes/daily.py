import random
from datetime import date as date_type
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import CTFChallenge, DailyChallenge, User
from app.routes.auth import get_current_user
from app.services.ai.council import AICouncil

router = APIRouter(prefix="/daily", tags=["daily"])

_council = AICouncil()


# ── Schemas ──────────────────────────────────────────────────────────────────


class DailyChallengeResponse(BaseModel):
    id: int
    title: str
    description: str
    difficulty: str
    points: int
    category: str
    date: str
    cve_id: str | None = None
    is_ai_generated: bool = True
    pipeline: dict = {}

    class Config:
        from_attributes = True


class DailyHistoryItem(BaseModel):
    date: str
    title: str
    difficulty: str
    category: str
    points: int
    cve_id: str | None = None
    challenge_id: int

    class Config:
        from_attributes = True


# ── Helpers ──────────────────────────────────────────────────────────────────


def _save_generated_challenge(db: Session, result: dict, today: str) -> DailyChallenge:
    """Persist an AI-generated challenge and link it as today's daily."""
    challenge = CTFChallenge(
        title=result["title"],
        description=result["description"],
        difficulty=result["difficulty"],
        flag=result["flag"],
        points=result["points"],
        category=result["category"],
        is_ai_generated=True,
        designed_by=result.get("designed_by"),
        approved_by=result.get("approved_by"),
    )
    db.add(challenge)
    db.flush()

    daily = DailyChallenge(
        challenge_id=challenge.id,
        date=today,
        cve_id=result.get("cve_id"),
        is_active=True,
    )
    db.add(daily)
    db.commit()
    db.refresh(daily)
    return daily


def _fallback_daily(db: Session, today: str) -> DailyChallenge | None:
    """Pick a random existing challenge that has never been used as a daily."""
    used_ids = [
        row[0]
        for row in db.query(DailyChallenge.challenge_id).all()
    ]
    query = db.query(CTFChallenge)
    if used_ids:
        query = query.filter(CTFChallenge.id.notin_(used_ids))
    candidates = query.all()
    if not candidates:
        return None

    chosen = random.choice(candidates)
    daily = DailyChallenge(
        challenge_id=chosen.id,
        date=today,
        is_active=True,
    )
    db.add(daily)
    db.commit()
    db.refresh(daily)
    return daily


# ── Routes ───────────────────────────────────────────────────────────────────


@router.get("/challenge", response_model=DailyChallengeResponse)
def get_daily_challenge(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = date_type.today().isoformat()

    # Check if a daily challenge already exists for today
    daily = db.query(DailyChallenge).filter(DailyChallenge.date == today).first()

    if not daily:
        # Attempt AI generation
        result = _council.generate_ctf_challenge(
            topic="daily cybersecurity challenge based on recent real-world vulnerabilities"
        )

        if result.get("approved"):
            daily = _save_generated_challenge(db, result, today)
        else:
            # Retry once with a different topic
            result = _council.generate_ctf_challenge(
                topic="daily defensive cybersecurity challenge covering common CVE patterns"
            )
            if result.get("approved"):
                daily = _save_generated_challenge(db, result, today)
            else:
                # Fallback: pick a random existing challenge
                daily = _fallback_daily(db, today)

        if not daily:
            raise HTTPException(
                status_code=503,
                detail="Unable to generate or select a daily challenge. Please try again later.",
            )

    # Load the linked CTF challenge
    challenge = (
        db.query(CTFChallenge)
        .filter(CTFChallenge.id == daily.challenge_id)
        .first()
    )
    if not challenge:
        raise HTTPException(status_code=404, detail="Linked challenge not found")

    return DailyChallengeResponse(
        id=challenge.id,
        title=challenge.title,
        description=challenge.description,
        difficulty=challenge.difficulty,
        points=challenge.points,
        category=challenge.category,
        date=daily.date,
        cve_id=daily.cve_id,
        is_ai_generated=challenge.is_ai_generated,
        pipeline={},
    )


@router.get("/history", response_model=List[DailyHistoryItem])
def get_daily_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(DailyChallenge, CTFChallenge)
        .join(CTFChallenge, CTFChallenge.id == DailyChallenge.challenge_id)
        .order_by(DailyChallenge.date.desc())
        .limit(30)
        .all()
    )

    return [
        DailyHistoryItem(
            date=daily.date,
            title=challenge.title,
            difficulty=challenge.difficulty,
            category=challenge.category,
            points=challenge.points,
            cve_id=daily.cve_id,
            challenge_id=challenge.id,
        )
        for daily, challenge in rows
    ]
