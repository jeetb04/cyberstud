import logging
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import CTFChallenge, Lab, User
from app.routes.auth import get_current_user
from app.services.ai.council import AICouncil

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["admin"])

# ── AI Council singleton ────────────────────────────────────────────────────
council = AICouncil()


# ── Admin dependency ─────────────────────────────────────────────────────────

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


# ── Schemas ──────────────────────────────────────────────────────────────────

class UserAdminResponse(BaseModel):
    id: int
    username: str
    email: str
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


class LabAdminResponse(BaseModel):
    id: int
    user_id: int
    container_id: str | None
    lab_type: str
    status: str
    port: int | None
    created_at: datetime

    class Config:
        from_attributes = True


class ChallengeAdminResponse(BaseModel):
    id: int
    title: str
    description: str
    difficulty: str
    flag: str
    points: int
    category: str
    is_ai_generated: bool
    created_at: datetime

    class Config:
        from_attributes = True


class GenerateChallengeRequest(BaseModel):
    category: str = "web"
    difficulty: str = "L1"


class GenerateChallengeTopicRequest(BaseModel):
    topic: str


class GenerateChallengeResponse(BaseModel):
    id: int | None = None
    title: str
    description: str
    difficulty: str
    flag: str
    points: int
    category: str
    is_ai_generated: bool = True
    approved: bool
    governance_reason: str
    evaluation_notes: list[str] = []
    pipeline: dict = {}


class GenerateLabRequest(BaseModel):
    lab_type: str = "vuln-lab"
    difficulty: str = "L1"


# ── Routes ───────────────────────────────────────────────────────────────────

@router.get("/users", response_model=List[UserAdminResponse])
def list_users(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.get("/labs", response_model=List[LabAdminResponse])
def list_all_labs(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return db.query(Lab).order_by(Lab.created_at.desc()).all()


@router.get("/challenges", response_model=List[ChallengeAdminResponse])
def list_all_challenges(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return db.query(CTFChallenge).order_by(CTFChallenge.id).all()


def _save_challenge_to_db(data: dict, db: Session) -> CTFChallenge | None:
    """Save an approved challenge to the database, returning the ORM object.

    Handles columns that may not yet exist on the model (designed_by,
    approved_by) gracefully via try/except.
    """
    challenge = CTFChallenge(
        title=data["title"],
        description=data["description"],
        difficulty=data["difficulty"],
        flag=data["flag"],
        points=data["points"],
        category=data["category"],
        is_ai_generated=True,
    )

    # These columns may not exist on the model yet
    for attr in ("designed_by", "approved_by"):
        if attr in data:
            try:
                setattr(challenge, attr, data[attr])
            except Exception:
                logger.debug("Column %s not available on CTFChallenge model — skipping.", attr)

    db.add(challenge)
    db.commit()
    db.refresh(challenge)
    return challenge


def _build_challenge_response(data: dict, db_id: int | None = None) -> dict:
    """Build a GenerateChallengeResponse-compatible dict from council output."""
    return {
        "id": db_id,
        "title": data.get("title", ""),
        "description": data.get("description", ""),
        "difficulty": data.get("difficulty", "L1"),
        "flag": data.get("flag", ""),
        "points": data.get("points", 100),
        "category": data.get("category", "misc"),
        "is_ai_generated": True,
        "approved": data.get("approved", False),
        "governance_reason": data.get("governance_reason", ""),
        "evaluation_notes": data.get("evaluation_notes", []),
        "pipeline": data.get("pipeline", {}),
    }


@router.post("/generate-challenge", response_model=GenerateChallengeResponse, status_code=201)
def generate_challenge(
    req: GenerateChallengeRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    data = council.generate_ctf_challenge(topic=req.category)

    db_id = None
    if data.get("approved"):
        challenge_obj = _save_challenge_to_db(data, db)
        db_id = challenge_obj.id

    return _build_challenge_response(data, db_id=db_id)


@router.post("/generate-challenge-topic", response_model=GenerateChallengeResponse, status_code=201)
def generate_challenge_topic(
    req: GenerateChallengeTopicRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    data = council.generate_ctf_challenge(topic=req.topic)

    db_id = None
    if data.get("approved"):
        challenge_obj = _save_challenge_to_db(data, db)
        db_id = challenge_obj.id

    return _build_challenge_response(data, db_id=db_id)


@router.post("/generate-lab", status_code=201)
def generate_lab(
    req: GenerateLabRequest,
    admin: User = Depends(require_admin),
):
    config = council.generate_lab_config(topic=req.lab_type)
    return {
        "message": "Lab configuration generated by AI Council",
        "config": config,
        "approved": config.get("approved", False),
        "governance_reason": config.get("governance_reason", ""),
        "evaluation_notes": config.get("evaluation_notes", []),
        "pipeline": config.get("pipeline", {}),
    }


@router.get("/council-status")
def get_council_status(
    admin: User = Depends(require_admin),
):
    return council.get_council_status()
