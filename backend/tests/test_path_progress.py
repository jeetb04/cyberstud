"""Unit tests for app.services.path_progress.recompute_path_progress."""

from app.models.models import UserPathProgress
from app.services.path_progress import recompute_path_progress

from tests.conftest import enroll, solve


def test_sequential_solve_advances_pointer(db, make_user, make_path):
    user = make_user()
    path, challenges = make_path("seq", num_challenges=3)
    enroll(db, user, path)

    # Solve step 1
    solve(db, user, challenges[0])
    updates = recompute_path_progress(db, user.id, challenges[0].id)
    assert len(updates) == 1
    assert updates[0]["advanced"] is True
    assert updates[0]["current_order"] == 2
    assert updates[0]["newly_completed"] is False
    assert updates[0]["completed"] is False

    upp = db.query(UserPathProgress).filter_by(user_id=user.id, path_id=path.id).one()
    assert upp.current_challenge_order == 2
    assert upp.completed_at is None

    # Solve step 2
    solve(db, user, challenges[1])
    updates = recompute_path_progress(db, user.id, challenges[1].id)
    assert updates[0]["current_order"] == 3
    db.refresh(upp)
    assert upp.current_challenge_order == 3


def test_out_of_order_solve_does_not_advance_pointer_but_counts(db, make_user, make_path):
    user = make_user()
    path, challenges = make_path("ooo", num_challenges=3)
    enroll(db, user, path)

    # Solve step 3 (skip steps 1, 2)
    solve(db, user, challenges[2])
    updates = recompute_path_progress(db, user.id, challenges[2].id)
    # Pointer didn't advance past step 1 because step 1 isn't solved yet.
    upp = db.query(UserPathProgress).filter_by(user_id=user.id, path_id=path.id).one()
    assert upp.current_challenge_order == 1
    assert upp.completed_at is None
    # And the function returns no "advanced"/"newly_completed" update for this row.
    assert updates == []  # nothing changed


def test_completion_via_out_of_order_solves(db, make_user, make_path):
    user = make_user()
    path, challenges = make_path("complete-ooo", num_challenges=3)
    enroll(db, user, path)

    # Solve in reverse order: 3, 2, then 1
    solve(db, user, challenges[2])
    recompute_path_progress(db, user.id, challenges[2].id)
    solve(db, user, challenges[1])
    recompute_path_progress(db, user.id, challenges[1].id)

    upp = db.query(UserPathProgress).filter_by(user_id=user.id, path_id=path.id).one()
    assert upp.completed_at is None  # step 1 still not solved

    # Solve the final missing step — triggers completion
    solve(db, user, challenges[0])
    updates = recompute_path_progress(db, user.id, challenges[0].id)

    assert len(updates) == 1
    assert updates[0]["newly_completed"] is True
    assert updates[0]["completed"] is True
    assert updates[0]["current_order"] == 3
    assert updates[0]["total_steps"] == 3

    db.refresh(upp)
    assert upp.completed_at is not None
    assert upp.current_challenge_order == 3


def test_idempotent_no_double_completion(db, make_user, make_path):
    """Calling recompute again after completion must NOT report newly_completed=True."""
    user = make_user()
    path, challenges = make_path("idem", num_challenges=2)
    enroll(db, user, path)

    solve(db, user, challenges[0])
    recompute_path_progress(db, user.id, challenges[0].id)
    solve(db, user, challenges[1])
    first = recompute_path_progress(db, user.id, challenges[1].id)
    assert first[0]["newly_completed"] is True

    # Re-call (simulates re-submission after the deduplication branch in ctf.py)
    second = recompute_path_progress(db, user.id, challenges[1].id)
    # No advancement, no completion transition — should return empty list.
    assert second == []


def test_non_enrolled_user_is_no_op(db, make_user, make_path):
    user = make_user()
    _path, challenges = make_path("not-enrolled", num_challenges=2)
    # NOTE: no enroll() call

    solve(db, user, challenges[0])
    updates = recompute_path_progress(db, user.id, challenges[0].id)
    assert updates == []


def test_challenge_in_multiple_paths_advances_all(db, make_user, make_path):
    """A single challenge can belong to multiple learning paths; solving it
    must update progress on every enrolled path that contains it."""
    from app.models.models import LearningPathChallenge

    user = make_user()
    path1, challenges1 = make_path("multi-1", num_challenges=2)
    path2, _challenges2 = make_path("multi-2", num_challenges=3)
    enroll(db, user, path1)
    enroll(db, user, path2)

    # Push path2's existing steps down by 1 to make room at order=1, then
    # insert challenges1[0] as the new first step of path2.
    existing = (
        db.query(LearningPathChallenge)
        .filter(LearningPathChallenge.path_id == path2.id)
        .order_by(LearningPathChallenge.order.desc())
        .all()
    )
    for lpc in existing:  # iterate desc to avoid unique-collision drama
        lpc.order = lpc.order + 1
    db.commit()
    db.add(
        LearningPathChallenge(
            path_id=path2.id,
            challenge_id=challenges1[0].id,
            order=1,
        )
    )
    db.commit()

    solve(db, user, challenges1[0])
    updates = recompute_path_progress(db, user.id, challenges1[0].id)
    # Both paths must report an advancement
    advanced_path_ids = {u["path_id"] for u in updates if u["advanced"]}
    assert path1.id in advanced_path_ids
    assert path2.id in advanced_path_ids
