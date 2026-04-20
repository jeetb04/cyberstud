import logging
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_db
from app.models.models import (
    AuditLog,
    CTFChallenge,
    ChallengeReport,
    Lab,
    User,
)
from app.routes.auth import get_current_user
from app.services.ai.council import AICouncil
from app.services.audit import log_event
from app.services.scheduler import run_content_cycle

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
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    log_event("admin_generate_challenge", user_id=admin.id, username=admin.username,
              detail=f"category={req.category} difficulty={req.difficulty}", ip=request.client.host)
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
    request: Request,
    admin: User = Depends(require_admin),
):
    log_event("admin_generate_lab", user_id=admin.id, username=admin.username,
              detail=f"lab_type={req.lab_type}", ip=request.client.host)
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


# ── Wave 0: curate queue, audit feed, quality metrics ───────────────────────


class CurateActionRequest(BaseModel):
    action: str  # 'approve' | 'reject'
    reason: str | None = None


@router.get("/council/drafts")
def list_council_drafts(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Return Council-generated drafts awaiting human curation."""
    drafts = (
        db.query(CTFChallenge)
        .filter(
            CTFChallenge.generated_by == "council",
            CTFChallenge.state == "draft",
        )
        .order_by(CTFChallenge.created_at.desc())
        .all()
    )
    return [
        {
            "id": c.id,
            "title": c.title,
            "description": c.description,
            "difficulty": c.difficulty,
            "points": c.points,
            "category": c.category,
            "flag": c.flag,
            "verified": c.verified,
            "verification_log": c.verification_log,
            "quality_score": c.quality_score,
            "created_at": c.created_at,
        }
        for c in drafts
    ]


@router.post("/council/curate/{challenge_id}")
def curate_draft(
    challenge_id: int,
    req: CurateActionRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """One-click approve or reject a Council draft."""
    challenge = db.query(CTFChallenge).filter(CTFChallenge.id == challenge_id).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")
    if challenge.state != "draft":
        raise HTTPException(status_code=400, detail=f"Challenge is {challenge.state}, not draft")

    if req.action == "approve":
        challenge.state = "published"
        challenge.approved_by = admin.username
    elif req.action == "reject":
        challenge.state = "rejected"
        challenge.verification_log = (
            (challenge.verification_log or "")
            + f"\n[curator:{admin.username}] rejected: {req.reason or 'no reason'}"
        )
    else:
        raise HTTPException(status_code=400, detail="action must be 'approve' or 'reject'")

    db.commit()
    log_event(
        f"admin_curate_{req.action}",
        user_id=admin.id,
        username=admin.username,
        detail=f"challenge_id={challenge_id} reason={req.reason}",
        ip=request.client.host if request.client else None,
    )
    return {"id": challenge.id, "state": challenge.state}


@router.post("/council/run-cycle")
def run_cycle_now(
    request: Request,
    admin: User = Depends(require_admin),
):
    """Force a content generation cycle immediately (manual trigger)."""
    summary = run_content_cycle()
    log_event(
        "admin_run_content_cycle",
        user_id=admin.id,
        username=admin.username,
        detail=f"drafted={summary['drafted_count']} rejected={summary['rejected_count']}",
        ip=request.client.host if request.client else None,
    )
    return summary


@router.get("/audit")
def audit_feed(
    limit: int = 100,
    offset: int = 0,
    action: str | None = None,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Paginated audit log feed for compliance / incident review."""
    q = db.query(AuditLog).order_by(AuditLog.created_at.desc())
    if action:
        q = q.filter(AuditLog.action == action)
    total = q.count()
    rows = q.offset(offset).limit(min(limit, 500)).all()
    return {
        "total": total,
        "items": [
            {
                "id": r.id,
                "action": r.action,
                "user_id": r.user_id,
                "username": r.username,
                "detail": r.detail,
                "ip": r.ip,
                "success": r.success,
                "created_at": r.created_at,
            }
            for r in rows
        ],
    }


@router.get("/quality-metrics")
def quality_metrics(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Public-facing quality North Star metrics."""
    total = db.query(CTFChallenge).count()
    generated = (
        db.query(CTFChallenge)
        .filter(CTFChallenge.generated_by == "council")
        .count()
    )
    published = db.query(CTFChallenge).filter(CTFChallenge.state == "published").count()
    drafts = db.query(CTFChallenge).filter(CTFChallenge.state == "draft").count()
    rejected = db.query(CTFChallenge).filter(CTFChallenge.state == "rejected").count()
    quarantined = db.query(CTFChallenge).filter(CTFChallenge.state == "quarantined").count()

    reports_total = db.query(ChallengeReport).count()
    reports_open = db.query(ChallengeReport).filter(ChallengeReport.resolved == False).count()

    governor_rejection_rate = (
        rejected / max(generated, 1) if generated else 0.0
    )
    generated_vs_authored_ratio = (
        generated / max(total, 1) if total else 0.0
    )

    return {
        "total_challenges": total,
        "published": published,
        "drafts_awaiting_curation": drafts,
        "rejected": rejected,
        "quarantined": quarantined,
        "generated_by_council": generated,
        "generated_vs_authored_ratio": round(generated_vs_authored_ratio, 3),
        "governor_rejection_rate": round(governor_rejection_rate, 3),
        "reports_total": reports_total,
        "reports_open": reports_open,
    }
