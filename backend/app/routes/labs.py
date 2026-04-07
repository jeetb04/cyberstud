import random
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Lab, User
from app.routes.auth import get_current_user

router = APIRouter(prefix="/labs", tags=["labs"])


# ── Schemas ──────────────────────────────────────────────────────────────────

class StartLabRequest(BaseModel):
    lab_type: str = "vuln-lab"


class StopLabRequest(BaseModel):
    lab_id: int


class LabResponse(BaseModel):
    id: int
    user_id: int
    container_id: str | None
    lab_type: str
    status: str
    port: int | None
    created_at: datetime

    class Config:
        from_attributes = True


class StartLabResponse(BaseModel):
    lab_url: str
    lab_id: int


# ── Routes ───────────────────────────────────────────────────────────────────

@router.post("/start", response_model=StartLabResponse)
def start_lab(
    req: StartLabRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    port = random.randint(9000, 9100)

    container_id = None
    try:
        import docker
        client = docker.from_env()
        container = client.containers.run(
            "vuln-lab:latest",
            detach=True,
            ports={"80/tcp": port},
            labels={"cyberrange": "true", "user_id": str(current_user.id)},
        )
        container_id = container.id
    except Exception as e:
        # If Docker is unavailable, still create a lab record with a mock container id
        container_id = f"mock-{random.randint(100000, 999999)}"

    lab = Lab(
        user_id=current_user.id,
        container_id=container_id,
        lab_type=req.lab_type,
        status="running",
        port=port,
    )
    db.add(lab)
    db.commit()
    db.refresh(lab)

    return StartLabResponse(lab_url=f"http://localhost:{port}", lab_id=lab.id)


@router.post("/stop")
def stop_lab(
    req: StopLabRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lab = db.query(Lab).filter(Lab.id == req.lab_id, Lab.user_id == current_user.id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")
    if lab.status == "stopped":
        raise HTTPException(status_code=400, detail="Lab already stopped")

    try:
        import docker
        client = docker.from_env()
        container = client.containers.get(lab.container_id)
        container.stop()
        container.remove()
    except Exception:
        pass  # Container may not exist (mock mode)

    lab.status = "stopped"
    db.commit()
    db.refresh(lab)

    return {"message": "Lab stopped", "lab_id": lab.id}


@router.get("/list", response_model=List[LabResponse])
def list_labs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    labs = db.query(Lab).filter(Lab.user_id == current_user.id).order_by(Lab.created_at.desc()).all()
    return labs
