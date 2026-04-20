"""Shared helper for resolving the set of challenges a user has solved.

Used by both `routes/learning.py` (for path detail / progress endpoints) and
`services/path_progress.py` (for advancing path progress on each correct
submission). Centralised so the two paths can never drift in their definition
of "solved".
"""

from sqlalchemy.orm import Session

from app.models.models import CTFSubmission


def get_solved_challenge_ids(db: Session, user_id: int) -> set[int]:
    """Return the set of challenge IDs the user has solved correctly.

    A challenge counts as solved as soon as the user has at least one
    submission with `is_correct == True` against it. We DISTINCT on
    challenge_id since users can submit multiple correct flags (e.g. on
    rotation), and we only care about the existence of any correct one.
    """
    rows = (
        db.query(CTFSubmission.challenge_id)
        .filter(
            CTFSubmission.user_id == user_id,
            CTFSubmission.is_correct == True,  # noqa: E712 — SQLAlchemy column comparison
        )
        .distinct()
        .all()
    )
    return {r[0] for r in rows}
