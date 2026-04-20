"""Content-freshness scheduler.

Runs the AI Council pipeline on a fixed cadence, verifies each generated
challenge, and persists survivors as `state='draft'` for human curation.
A single admin click promotes a draft to `published`.

This is the engine that turns the AI Council from a feature into a content
factory, addressing the #1 learner complaint (stale content) against the
incumbents.
"""

from __future__ import annotations

import logging
import os
from datetime import datetime

from app.database import SessionLocal
from app.models.models import CTFChallenge
from app.services.ai.council import AICouncil
from app.services.audit import log_event
from app.services.verification.solver import verify_challenge

logger = logging.getLogger(__name__)

_scheduler = None
_council: AICouncil | None = None

# How many drafts to generate per scheduled run.
DRAFTS_PER_RUN = int(os.environ.get("CS_COUNCIL_DRAFTS_PER_RUN", "3"))
# Cron-style interval (hours). 24h by default.
INTERVAL_HOURS = int(os.environ.get("CS_COUNCIL_INTERVAL_HOURS", "24"))


def _get_council() -> AICouncil:
    global _council
    if _council is None:
        _council = AICouncil()
    return _council


def _persist_draft(challenge: dict) -> int | None:
    """Persist a single verified challenge as draft. Returns row id or None."""

    db = SessionLocal()
    try:
        # Duplicate-title guard — avoid burying the curate queue in dupes.
        existing = (
            db.query(CTFChallenge)
            .filter(CTFChallenge.title == challenge.get("title"))
            .first()
        )
        if existing:
            return None

        row = CTFChallenge(
            title=challenge.get("title", "Untitled"),
            description=challenge.get("description", ""),
            difficulty=challenge.get("difficulty", "L1"),
            flag=challenge.get("flag", "FLAG{default}"),
            points=challenge.get("points", 100),
            category=challenge.get("category", "misc"),
            is_ai_generated=True,
            generated_by="council",
            state="draft",
            verified=bool(challenge.get("verified")),
            verification_log=challenge.get("verification_log"),
            quality_score=challenge.get("quality_score"),
            designed_by=challenge.get("designed_by"),
            approved_by=challenge.get("approved_by"),
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return row.id
    finally:
        db.close()


def run_content_cycle() -> dict:
    """Execute one generation cycle. Returns a summary dict for logging."""

    council = _get_council()
    drafted: list[int] = []
    rejected: list[dict] = []

    for _ in range(DRAFTS_PER_RUN):
        try:
            challenge = council.generate_ctf_challenge()
        except Exception as exc:  # noqa: BLE001
            logger.warning("council generation failed: %s", exc)
            rejected.append({"reason": f"generation_error:{type(exc).__name__}"})
            continue

        if not challenge.get("approved"):
            rejected.append(
                {
                    "title": challenge.get("title"),
                    "reason": challenge.get("governance_reason"),
                }
            )
            continue

        result = verify_challenge(challenge)
        challenge["verified"] = result.verified
        challenge["verification_log"] = result.to_log()

        if not result.verified:
            rejected.append({"title": challenge.get("title"), "reason": result.reasons})
            continue

        draft_id = _persist_draft(challenge)
        if draft_id:
            drafted.append(draft_id)

    summary = {
        "timestamp": datetime.utcnow().isoformat(),
        "drafted_ids": drafted,
        "drafted_count": len(drafted),
        "rejected_count": len(rejected),
        "rejected": rejected,
    }
    log_event(
        "council_content_cycle",
        detail=f"drafted={len(drafted)} rejected={len(rejected)}",
    )
    logger.info("content cycle complete: %s", summary)
    return summary


def start_scheduler() -> None:
    """Wire APScheduler into the running event loop. Idempotent."""

    global _scheduler
    if _scheduler is not None:
        return

    if os.environ.get("CS_DISABLE_SCHEDULER") == "1":
        logger.info("scheduler disabled via CS_DISABLE_SCHEDULER")
        return

    try:
        from apscheduler.schedulers.asyncio import AsyncIOScheduler
    except ImportError:
        logger.warning("APScheduler not installed — content engine disabled")
        return

    _scheduler = AsyncIOScheduler()
    _scheduler.add_job(
        run_content_cycle,
        "interval",
        hours=INTERVAL_HOURS,
        id="council_content_cycle",
        coalesce=True,
        max_instances=1,
        next_run_time=None,  # don't run immediately on boot
    )
    _scheduler.start()
    logger.info(
        "content scheduler started — every %sh, %s drafts/run",
        INTERVAL_HOURS,
        DRAFTS_PER_RUN,
    )


def shutdown_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        try:
            _scheduler.shutdown(wait=False)
        except Exception:
            pass
        _scheduler = None
