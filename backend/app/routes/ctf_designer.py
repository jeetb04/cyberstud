"""CTF Designer — learner-facing on-demand challenge generation via AI Council.

Lets authenticated users request personalized CTF challenges at a chosen
security level.  The AI Council designs, evaluates, governs, and verifies
the challenge before publishing it into the main CTF pool.
"""

import json
import logging
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_db
from app.models.models import (
    CTFChallenge,
    CTFDesignRequest,
    LearningPath,
    LearningPathChallenge,
    User,
)
from app.routes.auth import get_current_user
from app.services.ai.council import AICouncil, SECURITY_LEVEL_NAMES, SECURITY_LEVEL_PROMPTS
from app.services.verification.solver import verify_challenge
from app.services.audit import log_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ctf-designer", tags=["ctf-designer"])
limiter = Limiter(key_func=get_remote_address)

# Module-level singleton
_council = AICouncil()

VALID_CATEGORIES = [
    "web", "pwn", "crypto", "forensics", "misc", "network", "recon", "ai-security",
]

DAILY_QUOTA = 10  # max design requests per user per 24h


# ── Schemas ──────────────────────────────────────────────────────────────────


class SecurityLevelInfo(BaseModel):
    level: int
    name: str
    description: str
    recommended_for: str


class DesignChallengeRequest(BaseModel):
    category: str
    security_level: int = Field(ge=1, le=5)
    difficulty: str | None = None  # L1/L2/L3, auto-derived if omitted
    topic: str | None = None
    learning_path_id: int | None = None


class DesignChallengeResponse(BaseModel):
    request_id: int
    status: str
    challenge: dict | None = None
    pipeline: dict = {}
    governance_reason: str = ""
    evaluation_notes: list[str] = []
    verified: bool = False
    verification_reasons: list[str] = []
    saved_id: int | None = None
    learning_path_linked: bool = False
    error: str | None = None


class DesignRequestListItem(BaseModel):
    id: int
    category: str
    security_level: int
    difficulty: str | None
    topic: str | None
    status: str
    challenge_id: int | None
    challenge_title: str | None = None
    learning_path_id: int | None
    created_at: str
    completed_at: str | None


class AssignPathRequest(BaseModel):
    learning_path_id: int


# ── Security level definitions ───────────────────────────────────────────────

SECURITY_LEVELS = [
    SecurityLevelInfo(
        level=1,
        name="Unprotected",
        description="No defenses. Raw vulnerability, directly exploitable with basic payloads.",
        recommended_for="First-timers learning a new attack class",
    ),
    SecurityLevelInfo(
        level=2,
        name="Basic Defenses",
        description="Simple keyword blacklists and basic sanitization. Requires one creative bypass.",
        recommended_for="Beginners ready to think beyond textbook payloads",
    ),
    SecurityLevelInfo(
        level=3,
        name="Hardened",
        description="Industry-standard defenses (WAF, CSP, parameterized queries) with one exploitable gap.",
        recommended_for="Intermediate learners who understand defense mechanisms",
    ),
    SecurityLevelInfo(
        level=4,
        name="Fortified",
        description="Multiple overlapping defense layers. Requires chaining 2-3 techniques.",
        recommended_for="Advanced practitioners building exploit chains",
    ),
    SecurityLevelInfo(
        level=5,
        name="Red Team",
        description="Production-grade defense-in-depth. Multi-step recon, exploitation, and evasion.",
        recommended_for="Expert red teamers simulating real engagements",
    ),
]


# ── Helpers ──────────────────────────────────────────────────────────────────


def _check_daily_quota(db: Session, user_id: int) -> int:
    """Return how many requests the user has made in the last 24h."""
    cutoff = datetime.utcnow() - timedelta(hours=24)
    return (
        db.query(func.count(CTFDesignRequest.id))
        .filter(
            CTFDesignRequest.user_id == user_id,
            CTFDesignRequest.created_at >= cutoff,
        )
        .scalar()
        or 0
    )


def _append_challenge_to_path(
    db: Session, path_id: int, challenge_id: int
) -> bool:
    """Append a challenge to a learning path. Returns True if linked."""
    # Check not already linked
    existing = (
        db.query(LearningPathChallenge)
        .filter_by(path_id=path_id, challenge_id=challenge_id)
        .first()
    )
    if existing:
        return False

    max_order = (
        db.query(func.max(LearningPathChallenge.order))
        .filter_by(path_id=path_id)
        .scalar()
        or 0
    )
    link = LearningPathChallenge(
        path_id=path_id,
        challenge_id=challenge_id,
        order=max_order + 1,
    )
    db.add(link)
    return True


# ── Routes ───────────────────────────────────────────────────────────────────


@router.get("/security-levels", response_model=list[SecurityLevelInfo])
def get_security_levels():
    """Return the 5 security level definitions."""
    return SECURITY_LEVELS


@router.post("/request", response_model=DesignChallengeResponse)
@limiter.limit("5/hour")
def request_challenge(
    req: DesignChallengeRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Request the AI Council to design a personalized CTF challenge."""

    # Validate category
    if req.category not in VALID_CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid category '{req.category}'. Must be one of: {VALID_CATEGORIES}",
        )

    # Validate difficulty if provided
    if req.difficulty and req.difficulty not in ("L1", "L2", "L3"):
        raise HTTPException(status_code=400, detail="difficulty must be L1, L2, or L3")

    # Validate learning path exists
    if req.learning_path_id:
        path = db.query(LearningPath).get(req.learning_path_id)
        if not path:
            raise HTTPException(status_code=404, detail="Learning path not found")

    # Check daily quota
    used = _check_daily_quota(db, current_user.id)
    if used >= DAILY_QUOTA and not current_user.is_admin:
        raise HTTPException(
            status_code=429,
            detail=f"Daily design quota reached ({DAILY_QUOTA}/day). Try again tomorrow.",
        )

    # Create request record
    design_req = CTFDesignRequest(
        user_id=current_user.id,
        category=req.category,
        security_level=req.security_level,
        difficulty=req.difficulty,
        topic=req.topic,
        learning_path_id=req.learning_path_id,
        status="generating",
    )
    db.add(design_req)
    db.commit()
    db.refresh(design_req)

    # Run the AI Council pipeline
    try:
        result = _council.generate_ctf_challenge(
            topic=req.topic,
            security_level=req.security_level,
            difficulty=req.difficulty,
            category=req.category,
        )
    except Exception as exc:
        design_req.status = "failed"
        design_req.error_detail = str(exc)[:2000]
        design_req.completed_at = datetime.utcnow()
        db.commit()
        logger.error("CTF Designer pipeline failed: %s", exc)
        return DesignChallengeResponse(
            request_id=design_req.id,
            status="failed",
            error=f"Generation failed: {type(exc).__name__}",
        )

    # Verification gate
    verification = verify_challenge(result)
    result["verified"] = verification.verified
    result["verification_log"] = verification.to_log()

    approved = result.get("approved", False)
    verified = verification.verified

    saved_id = None
    path_linked = False

    if approved and verified:
        # Save as published (council already approved + verified)
        defenses_json = json.dumps(result.get("defenses", []))
        challenge = CTFChallenge(
            title=result.get("title", "Untitled"),
            description=result.get("description", ""),
            difficulty=result.get("difficulty", "L1"),
            flag=result.get("flag", "FLAG{default}"),
            points=result.get("points", 100),
            category=result.get("category", req.category),
            is_ai_generated=True,
            generated_by="council",
            state="published",
            verified=True,
            verification_log=result.get("verification_log"),
            quality_score=result.get("quality_score"),
            security_level=req.security_level,
            defenses=defenses_json,
            requested_by_user_id=current_user.id,
        )
        for field in ("designed_by", "approved_by", "mitre_attack_id", "owasp_category", "tags"):
            if hasattr(challenge, field) and field in result:
                setattr(challenge, field, result[field])

        db.add(challenge)
        db.commit()
        db.refresh(challenge)
        saved_id = challenge.id

        # Link to learning path if requested
        if req.learning_path_id:
            path_linked = _append_challenge_to_path(
                db, req.learning_path_id, challenge.id
            )
            db.commit()

        design_req.status = "completed"
        design_req.challenge_id = challenge.id
    elif not approved:
        design_req.status = "rejected"
        design_req.error_detail = result.get("governance_reason", "Rejected by governor")
    else:
        design_req.status = "failed"
        design_req.error_detail = f"Verification failed: {verification.reasons}"

    design_req.completed_at = datetime.utcnow()
    db.commit()

    log_event(
        "ctf_designer_request",
        user_id=current_user.id,
        username=current_user.username,
        detail=(
            f"sl={req.security_level} cat={req.category} "
            f"approved={approved} verified={verified} saved_id={saved_id}"
        ),
        success=bool(saved_id),
    )

    # Build response (hide flag from non-admins)
    challenge_data = None
    if result:
        challenge_data = {
            "title": result.get("title", ""),
            "description": result.get("description", ""),
            "difficulty": result.get("difficulty", "L1"),
            "points": result.get("points", 100),
            "category": result.get("category", ""),
            "security_level": req.security_level,
            "security_level_name": SECURITY_LEVEL_NAMES.get(req.security_level, ""),
            "defenses": result.get("defenses", []),
            "approved": approved,
        }
        if current_user.is_admin:
            challenge_data["flag"] = result.get("flag")

    return DesignChallengeResponse(
        request_id=design_req.id,
        status=design_req.status,
        challenge=challenge_data,
        pipeline=result.get("pipeline", {}),
        governance_reason=result.get("governance_reason", ""),
        evaluation_notes=result.get("evaluation_notes", []),
        verified=verified,
        verification_reasons=verification.reasons,
        saved_id=saved_id,
        learning_path_linked=path_linked,
        error=design_req.error_detail if design_req.status in ("failed", "rejected") else None,
    )


@router.get("/my-requests", response_model=list[DesignRequestListItem])
def list_my_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
):
    """List the current user's CTF design requests."""
    requests = (
        db.query(CTFDesignRequest)
        .filter_by(user_id=current_user.id)
        .order_by(CTFDesignRequest.created_at.desc())
        .offset(offset)
        .limit(min(limit, 100))
        .all()
    )

    items = []
    for r in requests:
        challenge_title = None
        if r.challenge_id:
            ch = db.query(CTFChallenge).get(r.challenge_id)
            if ch:
                challenge_title = ch.title

        items.append(
            DesignRequestListItem(
                id=r.id,
                category=r.category,
                security_level=r.security_level,
                difficulty=r.difficulty,
                topic=r.topic,
                status=r.status,
                challenge_id=r.challenge_id,
                challenge_title=challenge_title,
                learning_path_id=r.learning_path_id,
                created_at=r.created_at.isoformat() if r.created_at else "",
                completed_at=r.completed_at.isoformat() if r.completed_at else None,
            )
        )

    return items


@router.post("/request/{request_id}/assign-path")
def assign_to_path(
    request_id: int,
    req: AssignPathRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Assign a completed design request's challenge to a learning path."""
    design_req = db.query(CTFDesignRequest).get(request_id)
    if not design_req:
        raise HTTPException(status_code=404, detail="Design request not found")

    if design_req.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not your design request")

    if design_req.status != "completed" or not design_req.challenge_id:
        raise HTTPException(status_code=400, detail="Challenge not yet generated or failed")

    path = db.query(LearningPath).get(req.learning_path_id)
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")

    linked = _append_challenge_to_path(db, req.learning_path_id, design_req.challenge_id)
    if not linked:
        raise HTTPException(status_code=409, detail="Challenge already in this path")

    design_req.learning_path_id = req.learning_path_id
    db.commit()

    return {"detail": "Challenge linked to learning path", "path_id": req.learning_path_id}
