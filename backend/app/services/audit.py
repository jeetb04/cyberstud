"""Structured audit logging for security-sensitive operations.

Persists to the `audit_logs` table so enterprise / compliance views can be built,
and mirrors each entry to stdout as JSON for shipping to a log aggregator.
"""

import json
import logging
from datetime import datetime, timezone

from app.database import SessionLocal
from app.models.models import AuditLog

audit_logger = logging.getLogger("audit")

if not audit_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    audit_logger.addHandler(handler)
    audit_logger.setLevel(logging.INFO)


def log_event(
    action: str,
    user_id: int | None = None,
    username: str | None = None,
    detail: str = "",
    ip: str | None = None,
    user_agent: str | None = None,
    success: bool = True,
) -> None:
    """Emit a structured audit log entry (DB + stdout)."""

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "user_id": user_id,
        "username": username,
        "detail": detail,
        "ip": ip,
        "user_agent": user_agent,
        "success": success,
    }
    # Stdout (for log shippers)
    audit_logger.info(json.dumps(entry))

    # DB sink (best-effort — never break the request path if audit fails)
    db = SessionLocal()
    try:
        row = AuditLog(
            action=action,
            user_id=user_id,
            username=username,
            detail=detail[:4000] if detail else None,
            ip=ip,
            user_agent=user_agent,
            success=success,
        )
        db.add(row)
        db.commit()
    except Exception as exc:  # noqa: BLE001
        audit_logger.warning("audit DB write failed: %s", exc)
        try:
            db.rollback()
        except Exception:
            pass
    finally:
        db.close()
