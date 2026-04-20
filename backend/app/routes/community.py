"""Community layer — writeups, votes, solve feed, broken-challenge reports.

Writeups are gated on having solved the challenge (no spoilers for unsolved
players). Reports auto-quarantine challenges past a threshold to protect trust
faster than any marketing can rebuild it.
"""

from __future__ import annotations

import logging
import os
from datetime import datetime
from typing import List

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import (
    CTFChallenge,
    CTFSubmission,
    ChallengeReport,
    SolveEvent,
    User,
    Writeup,
    WriteupVote,
)
from app.routes.auth import get_current_user
from app.services.audit import log_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/community", tags=["community"])

# Auto-quarantine threshold: this many unresolved reports flips the challenge
# state to 'quarantined' so it disappears from the public list immediately.
QUARANTINE_THRESHOLD = int(os.environ.get("CS_QUARANTINE_THRESHOLD", "3"))

DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")


# ── Schemas ──────────────────────────────────────────────────────────────────


class WriteupCreate(BaseModel):
    challenge_id: int
    title: str = Field(min_length=4, max_length=200)
    content_md: str = Field(min_length=50, max_length=20000)


class WriteupOut(BaseModel):
    id: int
    user_id: int
    username: str
    challenge_id: int
    title: str
    content_md: str | None  # null when locked
    votes: int
    is_ai_draft: bool
    locked: bool
    created_at: datetime

    class Config:
        from_attributes = True


class VoteRequest(BaseModel):
    value: int  # +1 or -1


class ReportRequest(BaseModel):
    challenge_id: int
    reason: str  # broken_flag | unsolvable | offensive | other
    detail: str | None = None


class FeedEntry(BaseModel):
    user_id: int
    username: str
    challenge_id: int
    challenge_title: str
    points_awarded: int
    first_blood: bool
    created_at: datetime


# ── Helpers ──────────────────────────────────────────────────────────────────


def _user_solved(db: Session, user_id: int, challenge_id: int) -> bool:
    return (
        db.query(CTFSubmission)
        .filter(
            CTFSubmission.user_id == user_id,
            CTFSubmission.challenge_id == challenge_id,
            CTFSubmission.is_correct == True,
        )
        .first()
        is not None
    )


def post_discord(content: str) -> None:
    """Best-effort Discord webhook. Never raises."""
    if not DISCORD_WEBHOOK_URL:
        return
    try:
        httpx.post(DISCORD_WEBHOOK_URL, json={"content": content}, timeout=3.0)
    except Exception as exc:  # noqa: BLE001
        logger.debug("discord webhook failed: %s", exc)


# ── Routes: writeups ─────────────────────────────────────────────────────────


@router.get("/challenges/{challenge_id}/writeups", response_model=List[WriteupOut])
def list_writeups(
    challenge_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return writeups for a challenge. Bodies are masked until the user solves."""
    challenge = db.query(CTFChallenge).filter(CTFChallenge.id == challenge_id).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")

    locked = not _user_solved(db, current_user.id, challenge_id)

    rows = (
        db.query(Writeup, User.username)
        .join(User, Writeup.user_id == User.id)
        .filter(Writeup.challenge_id == challenge_id)
        .order_by(desc(Writeup.votes), desc(Writeup.created_at))
        .all()
    )
    out: list[WriteupOut] = []
    for w, username in rows:
        out.append(
            WriteupOut(
                id=w.id,
                user_id=w.user_id,
                username=username,
                challenge_id=w.challenge_id,
                title=w.title,
                content_md=None if locked else w.content_md,
                votes=w.votes,
                is_ai_draft=w.is_ai_draft,
                locked=locked,
                created_at=w.created_at,
            )
        )
    return out


@router.post("/writeups", response_model=WriteupOut, status_code=201)
def create_writeup(
    req: WriteupCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Post a writeup. Must have solved the challenge first."""
    if not _user_solved(db, current_user.id, req.challenge_id):
        raise HTTPException(status_code=403, detail="Solve the challenge before posting a writeup")

    w = Writeup(
        user_id=current_user.id,
        challenge_id=req.challenge_id,
        title=req.title.strip(),
        content_md=req.content_md,
    )
    db.add(w)
    db.commit()
    db.refresh(w)

    log_event(
        "writeup_create",
        user_id=current_user.id,
        username=current_user.username,
        detail=f"writeup_id={w.id} challenge_id={req.challenge_id}",
        ip=request.client.host if request.client else None,
    )
    return WriteupOut(
        id=w.id,
        user_id=w.user_id,
        username=current_user.username,
        challenge_id=w.challenge_id,
        title=w.title,
        content_md=w.content_md,
        votes=w.votes,
        is_ai_draft=w.is_ai_draft,
        locked=False,
        created_at=w.created_at,
    )


@router.post("/writeups/{writeup_id}/vote")
def vote_writeup(
    writeup_id: int,
    req: VoteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if req.value not in (1, -1):
        raise HTTPException(status_code=400, detail="value must be +1 or -1")

    w = db.query(Writeup).filter(Writeup.id == writeup_id).first()
    if not w:
        raise HTTPException(status_code=404, detail="Writeup not found")
    if w.user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot vote on your own writeup")

    existing = (
        db.query(WriteupVote)
        .filter(
            WriteupVote.user_id == current_user.id,
            WriteupVote.writeup_id == writeup_id,
        )
        .first()
    )
    if existing:
        if existing.value == req.value:
            return {"writeup_id": writeup_id, "votes": w.votes, "your_vote": req.value}
        # flipping vote: -2 swing
        w.votes += req.value - existing.value
        existing.value = req.value
    else:
        db.add(
            WriteupVote(
                user_id=current_user.id,
                writeup_id=writeup_id,
                value=req.value,
            )
        )
        w.votes += req.value
    db.commit()
    return {"writeup_id": writeup_id, "votes": w.votes, "your_vote": req.value}


# ── Routes: solve feed ──────────────────────────────────────────────────────


@router.get("/feed", response_model=List[FeedEntry])
def solve_feed(
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """Global recent-solves feed (public)."""
    rows = (
        db.query(SolveEvent, User.username, CTFChallenge.title)
        .join(User, SolveEvent.user_id == User.id)
        .join(CTFChallenge, SolveEvent.challenge_id == CTFChallenge.id)
        .order_by(SolveEvent.created_at.desc())
        .limit(min(limit, 200))
        .all()
    )
    return [
        FeedEntry(
            user_id=ev.user_id,
            username=username,
            challenge_id=ev.challenge_id,
            challenge_title=title,
            points_awarded=ev.points_awarded,
            first_blood=ev.first_blood,
            created_at=ev.created_at,
        )
        for ev, username, title in rows
    ]


# ── Routes: report broken challenge ──────────────────────────────────────────


@router.post("/challenges/{challenge_id}/report", status_code=201)
def report_challenge(
    challenge_id: int,
    req: ReportRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Report a broken / unsolvable / offensive challenge.
    Auto-quarantines past CS_QUARANTINE_THRESHOLD unresolved reports."""
    challenge = db.query(CTFChallenge).filter(CTFChallenge.id == challenge_id).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")

    report = ChallengeReport(
        user_id=current_user.id,
        challenge_id=challenge_id,
        reason=req.reason[:60],
        detail=(req.detail or "")[:2000],
    )
    db.add(report)

    open_count = (
        db.query(ChallengeReport)
        .filter(
            ChallengeReport.challenge_id == challenge_id,
            ChallengeReport.resolved == False,
        )
        .count()
    ) + 1  # include the one we just added

    quarantined = False
    if open_count >= QUARANTINE_THRESHOLD and challenge.state == "published":
        challenge.state = "quarantined"
        challenge.rejection_count = (challenge.rejection_count or 0) + 1
        quarantined = True

    db.commit()

    log_event(
        "challenge_report",
        user_id=current_user.id,
        username=current_user.username,
        detail=f"challenge_id={challenge_id} reason={req.reason} quarantined={quarantined}",
        ip=request.client.host if request.client else None,
    )
    if quarantined:
        post_discord(f":warning: Challenge **{challenge.title}** auto-quarantined after {open_count} reports.")

    return {"reported": True, "open_reports": open_count, "quarantined": quarantined}
