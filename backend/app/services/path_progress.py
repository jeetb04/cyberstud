"""Recompute UserPathProgress when a user solves a CTF challenge.

The principle:
- `current_challenge_order` is the lowest 1-indexed step the user has NOT yet
  solved. So if steps 1, 2, 3 are solved and step 4 is not, the order is 4.
  Out-of-order solves (e.g. solving step 5 before step 2) do NOT advance the
  pointer past the first unsolved step — but they do count toward total
  completion. Solving the final remaining step in any order sets
  `completed_at`.
- We only ever update rows for paths the user is enrolled in
  (a UserPathProgress row exists). Solving a challenge in a non-enrolled
  path is a no-op.
- The function returns one dict per touched path so the caller can award
  XP / badges / Discord notifications for newly-completed paths.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models.models import (
    LearningPath,
    LearningPathChallenge,
    UserPathProgress,
)
from app.services.solves import get_solved_challenge_ids


def recompute_path_progress(
    db: Session, user_id: int, solved_challenge_id: int
) -> list[dict]:
    """For every path the user is enrolled in that contains
    `solved_challenge_id`, recompute progress.

    Returns a list of update descriptors:
        {
            "path_id": int,
            "path_name": str,
            "completed": bool,        # True if the path is now complete
            "newly_completed": bool,  # True only on the transition None -> set
            "advanced": bool,         # True if current_challenge_order moved
            "current_order": int,
            "total_steps": int,
        }
    """
    # 1. Find candidate paths: those that include this challenge
    candidate_path_ids = [
        row[0]
        for row in (
            db.query(LearningPathChallenge.path_id)
            .filter(LearningPathChallenge.challenge_id == solved_challenge_id)
            .distinct()
            .all()
        )
    ]
    if not candidate_path_ids:
        return []

    # 2. Of those, find the user's enrolled progress rows
    progress_rows = (
        db.query(UserPathProgress)
        .filter(
            UserPathProgress.user_id == user_id,
            UserPathProgress.path_id.in_(candidate_path_ids),
        )
        .all()
    )
    if not progress_rows:
        return []

    # 3. Cache the user's solved set once (used per path)
    solved_ids = get_solved_challenge_ids(db, user_id)
    # The submission for the just-solved challenge is already committed by
    # the caller before we run, so the freshly-solved id will be present in
    # `solved_ids`. Belt-and-suspenders: include it explicitly.
    solved_ids.add(solved_challenge_id)

    updates: list[dict] = []

    for progress in progress_rows:
        path: Optional[LearningPath] = (
            db.query(LearningPath)
            .filter(LearningPath.id == progress.path_id)
            .first()
        )
        if path is None:
            continue  # orphaned progress row — skip

        path_challenges = (
            db.query(LearningPathChallenge)
            .filter(LearningPathChallenge.path_id == progress.path_id)
            .order_by(LearningPathChallenge.order)
            .all()
        )
        total_steps = len(path_challenges)
        if total_steps == 0:
            continue  # empty path — nothing to advance

        # current_order = 1 + count of leading consecutive solves
        new_order = 1
        for lpc in path_challenges:
            if lpc.challenge_id in solved_ids:
                new_order += 1
            else:
                break  # first unsolved step found

        # All challenges solved (regardless of solve order) = completion
        all_solved = all(lpc.challenge_id in solved_ids for lpc in path_challenges)

        was_completed = progress.completed_at is not None
        newly_completed = False

        if all_solved:
            new_order = min(new_order, total_steps)  # clamp
            if not was_completed:
                progress.completed_at = datetime.utcnow()
                newly_completed = True

        old_order = progress.current_challenge_order or 1
        advanced = new_order > old_order
        if advanced:
            progress.current_challenge_order = new_order

        if newly_completed or advanced:
            updates.append(
                {
                    "path_id": path.id,
                    "path_name": path.name,
                    "completed": all_solved or was_completed,
                    "newly_completed": newly_completed,
                    "advanced": advanced,
                    "current_order": progress.current_challenge_order,
                    "total_steps": total_steps,
                }
            )

    if updates:
        db.commit()

    return updates
