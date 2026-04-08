"""AI Council API routes — exposes the council pipeline directly."""

import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import CTFChallenge
from app.routes.auth import get_current_user
from app.models.models import User
from app.services.ai.council import AICouncil

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/council", tags=["ai-council"])

# Module-level singleton
_council = AICouncil()


# ── Schemas ──────────────────────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    topic: str | None = None
    save: bool = True  # Whether to save approved challenges to DB


class CouncilChallengeResponse(BaseModel):
    title: str
    description: str
    difficulty: str
    flag: str | None = None  # Hidden from non-admin
    points: int
    category: str
    approved: bool
    governance_reason: str
    evaluation_notes: list[str] = []
    pipeline: dict = {}
    saved_id: int | None = None


class CouncilLabResponse(BaseModel):
    name: str
    description: str
    vulnerabilities: list[str] = []
    docker_config: dict = {}
    approved: bool
    governance_reason: str
    evaluation_notes: list[str] = []
    pipeline: dict = {}


# ── Routes ───────────────────────────────────────────────────────────────────

@router.get("/status")
def council_status():
    """Get the status of all AI council members."""
    return _council.get_council_status()


@router.post("/generate-challenge", response_model=CouncilChallengeResponse)
def generate_challenge(
    req: GenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a CTF challenge through the full AI Council pipeline."""
    logger.info("User %s requesting challenge generation: %s", current_user.username, req.topic)

    result = _council.generate_ctf_challenge(topic=req.topic)

    saved_id = None
    if result.get("approved") and req.save:
        challenge = CTFChallenge(
            title=result.get("title", "Untitled"),
            description=result.get("description", ""),
            difficulty=result.get("difficulty", "L1"),
            flag=result.get("flag", "FLAG{default}"),
            points=result.get("points", 100),
            category=result.get("category", "misc"),
            is_ai_generated=True,
        )
        # Set optional fields if they exist on the model
        for field in ("designed_by", "approved_by", "mitre_attack_id", "owasp_category", "tags"):
            if hasattr(challenge, field) and field in result:
                setattr(challenge, field, result[field])

        db.add(challenge)
        db.commit()
        db.refresh(challenge)
        saved_id = challenge.id

    return CouncilChallengeResponse(
        title=result.get("title", ""),
        description=result.get("description", ""),
        difficulty=result.get("difficulty", "L1"),
        flag=result.get("flag") if current_user.is_admin else None,
        points=result.get("points", 100),
        category=result.get("category", "misc"),
        approved=result.get("approved", False),
        governance_reason=result.get("governance_reason", ""),
        evaluation_notes=result.get("evaluation_notes", []),
        pipeline=result.get("pipeline", {}),
        saved_id=saved_id,
    )


@router.post("/generate-lab", response_model=CouncilLabResponse)
def generate_lab(
    req: GenerateRequest,
    current_user: User = Depends(get_current_user),
):
    """Generate a lab config through the full AI Council pipeline."""
    logger.info("User %s requesting lab generation: %s", current_user.username, req.topic)

    result = _council.generate_lab_config(topic=req.topic)

    return CouncilLabResponse(
        name=result.get("name", ""),
        description=result.get("description", ""),
        vulnerabilities=result.get("vulnerabilities", []),
        docker_config=result.get("docker_config", {}),
        approved=result.get("approved", False),
        governance_reason=result.get("governance_reason", ""),
        evaluation_notes=result.get("evaluation_notes", []),
        pipeline=result.get("pipeline", {}),
    )
