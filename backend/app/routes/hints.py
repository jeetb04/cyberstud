from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_db
from app.models.models import ChallengeHint, CTFChallenge, HintRequest, User
from app.routes.auth import get_current_user
from app.services.ai.groq_provider import GroqProvider

router = APIRouter(prefix="/hints", tags=["hints"])
limiter = Limiter(key_func=get_remote_address)

_groq = GroqProvider()

# ── Constants ───────────────────────────────────────────────────────────────

HINT_COSTS = {1: 10, 2: 25, 3: 50}

FALLBACK_HINTS = {
    1: "Think about common vulnerability patterns in this category. What tools would you normally use?",
    2: "Research the OWASP Top 10 or CVE databases for similar vulnerability types. The technique is well-documented.",
    3: "Try using automated scanning tools first, then manual exploitation. The vulnerability follows standard patterns.",
}

HINT_SYSTEM_PROMPTS = {
    1: (
        "You are a CTF hint assistant. Provide a vague directional hint. "
        "Do NOT reveal the technique or answer. Just point in the right direction. "
        "Respond as JSON with a single field: \"hint\" (string)."
    ),
    2: (
        "You are a CTF hint assistant. Provide a more specific hint mentioning the technique "
        "or tool category needed. Do NOT give the exact solution. "
        "Respond as JSON with a single field: \"hint\" (string)."
    ),
    3: (
        "You are a CTF hint assistant. Provide a detailed walkthrough hint that gets very close "
        "to the solution without giving the exact flag. "
        "Respond as JSON with a single field: \"hint\" (string)."
    ),
}


# ── Schemas ─────────────────────────────────────────────────────────────────

class HintRequestBody(BaseModel):
    challenge_id: int
    hint_level: int


class HintResponse(BaseModel):
    hint_text: str
    points_deducted: int
    hint_level: int


class UnlockedHint(BaseModel):
    hint_level: int
    hint_text: str
    points_cost: int
    requested_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ── Helpers ─────────────────────────────────────────────────────────────────

def _generate_hint(challenge: CTFChallenge, hint_level: int) -> str:
    """Generate a hint via Groq or return a fallback if unavailable."""
    if not _groq.is_available:
        return FALLBACK_HINTS[hint_level]

    user_prompt = (
        f"Challenge Title: {challenge.title}\n"
        f"Description: {challenge.description}\n"
        f"Category: {challenge.category}\n"
        f"Difficulty: {challenge.difficulty}\n"
        f"\nProvide a level {hint_level} hint for this CTF challenge."
    )

    try:
        result = _groq._call_api(HINT_SYSTEM_PROMPTS[hint_level], user_prompt)
        return result.get("hint", FALLBACK_HINTS[hint_level])
    except Exception:
        return FALLBACK_HINTS[hint_level]


# ── Routes ──────────────────────────────────────────────────────────────────

@router.post("/request", response_model=HintResponse)
@limiter.limit("10/minute")
def request_hint(
    body: HintRequestBody,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Validate hint level
    if body.hint_level not in (1, 2, 3):
        raise HTTPException(status_code=400, detail="hint_level must be 1, 2, or 3")

    # Check challenge exists
    challenge = db.query(CTFChallenge).filter(CTFChallenge.id == body.challenge_id).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")

    # Check if this user already requested this exact hint level for this challenge
    existing_request = (
        db.query(HintRequest)
        .filter(
            HintRequest.user_id == current_user.id,
            HintRequest.challenge_id == body.challenge_id,
            HintRequest.hint_level == body.hint_level,
        )
        .first()
    )
    if existing_request:
        return HintResponse(
            hint_text=existing_request.ai_response,
            points_deducted=0,
            hint_level=body.hint_level,
        )

    # Check if a ChallengeHint already exists for this challenge + level (cached)
    cached_hint = (
        db.query(ChallengeHint)
        .filter(
            ChallengeHint.challenge_id == body.challenge_id,
            ChallengeHint.hint_level == body.hint_level,
        )
        .first()
    )

    if cached_hint:
        hint_text = cached_hint.hint_text
    else:
        # Generate hint via Groq
        hint_text = _generate_hint(challenge, body.hint_level)

        # Save ChallengeHint for future users
        cached_hint = ChallengeHint(
            challenge_id=body.challenge_id,
            hint_level=body.hint_level,
            hint_text=hint_text,
            points_cost=HINT_COSTS[body.hint_level],
            is_ai_generated=_groq.is_available,
        )
        db.add(cached_hint)

    # Deduct XP from user (allow going negative)
    points_deducted = HINT_COSTS[body.hint_level]
    current_user.xp -= points_deducted

    # Save per-user HintRequest record
    hint_request = HintRequest(
        user_id=current_user.id,
        challenge_id=body.challenge_id,
        hint_level=body.hint_level,
        ai_response=hint_text,
        requested_at=datetime.utcnow(),
    )
    db.add(hint_request)
    db.commit()

    return HintResponse(
        hint_text=hint_text,
        points_deducted=points_deducted,
        hint_level=body.hint_level,
    )


@router.get("/challenge/{challenge_id}", response_model=List[UnlockedHint])
def get_unlocked_hints(
    challenge_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(HintRequest, ChallengeHint)
        .join(
            ChallengeHint,
            (ChallengeHint.challenge_id == HintRequest.challenge_id)
            & (ChallengeHint.hint_level == HintRequest.hint_level),
        )
        .filter(
            HintRequest.user_id == current_user.id,
            HintRequest.challenge_id == challenge_id,
        )
        .all()
    )

    return [
        UnlockedHint(
            hint_level=hr.hint_level,
            hint_text=ch.hint_text,
            points_cost=ch.points_cost,
            requested_at=hr.requested_at,
        )
        for hr, ch in rows
    ]
