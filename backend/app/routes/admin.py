import json
import random
import string
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import CTFChallenge, Lab, User
from app.routes.auth import get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])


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


class GenerateLabRequest(BaseModel):
    lab_type: str = "vuln-lab"
    difficulty: str = "L1"


# ── AI Council challenge / lab generation ────────────────────────────────────

def _ai_generate_challenge(category: str, difficulty: str) -> dict:
    """
    Simulate an AI council generating a new CTF challenge.
    In production, this would call out to an LLM orchestration pipeline.
    """
    points_map = {"L1": 100, "L2": 200, "L3": 300}
    random_suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    flag = f"FLAG{{ai_generated_{random_suffix}}}"

    templates = {
        "web": {
            "title": f"AI Web Challenge - {random_suffix}",
            "description": (
                "An AI-generated web exploitation challenge. "
                "Find the vulnerability in the target web application and capture the flag. "
                "Hint: Look closely at input validation and server-side processing."
            ),
        },
        "pwn": {
            "title": f"AI Pwn Challenge - {random_suffix}",
            "description": (
                "An AI-generated binary exploitation challenge. "
                "Analyze the provided binary, find the vulnerability, and exploit it to get the flag."
            ),
        },
        "recon": {
            "title": f"AI Recon Challenge - {random_suffix}",
            "description": (
                "An AI-generated reconnaissance challenge. "
                "Use your OSINT and enumeration skills to discover hidden information and capture the flag."
            ),
        },
        "crypto": {
            "title": f"AI Crypto Challenge - {random_suffix}",
            "description": (
                "An AI-generated cryptography challenge. "
                "Break the encryption scheme to recover the plaintext flag."
            ),
        },
    }

    template = templates.get(category, templates["web"])

    return {
        "title": template["title"],
        "description": template["description"],
        "difficulty": difficulty,
        "flag": flag,
        "points": points_map.get(difficulty, 100),
        "category": category,
        "is_ai_generated": True,
    }


def _ai_generate_lab_config(lab_type: str, difficulty: str) -> dict:
    """
    Simulate an AI council generating a lab configuration.
    In production, this would generate Docker Compose or Terraform configs via LLM.
    """
    random_suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))

    return {
        "lab_name": f"ai-lab-{random_suffix}",
        "lab_type": lab_type,
        "difficulty": difficulty,
        "docker_compose": {
            "version": "3.8",
            "services": {
                "vulnerable-app": {
                    "image": f"vuln-{lab_type}:latest",
                    "ports": ["8080:80"],
                    "environment": {
                        "DIFFICULTY": difficulty,
                        "FLAG": f"FLAG{{lab_{random_suffix}}}",
                    },
                },
                "attacker-tools": {
                    "image": "kali-tools:latest",
                    "network_mode": "host",
                },
            },
        },
        "generated_at": datetime.utcnow().isoformat(),
        "is_ai_generated": True,
    }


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


@router.post("/generate-challenge", response_model=ChallengeAdminResponse, status_code=201)
def generate_challenge(
    req: GenerateChallengeRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if req.difficulty not in ("L1", "L2", "L3"):
        raise HTTPException(status_code=400, detail="Difficulty must be L1, L2, or L3")

    data = _ai_generate_challenge(req.category, req.difficulty)
    challenge = CTFChallenge(**data)
    db.add(challenge)
    db.commit()
    db.refresh(challenge)
    return challenge


@router.post("/generate-lab", status_code=201)
def generate_lab(
    req: GenerateLabRequest,
    admin: User = Depends(require_admin),
):
    if req.difficulty not in ("L1", "L2", "L3"):
        raise HTTPException(status_code=400, detail="Difficulty must be L1, L2, or L3")

    config = _ai_generate_lab_config(req.lab_type, req.difficulty)
    return {"message": "Lab configuration generated by AI council", "config": config}
