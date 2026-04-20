"""Test fixtures for path_progress + adjacent backend tests.

Uses an in-memory SQLite engine so tests are hermetic and fast. We construct
the engine BEFORE importing app modules that read DATABASE_URL on import,
by setting the env var first.
"""

import os
import sys
import tempfile

# Force a tempfile-based SQLite (NOT :memory:, which would give each
# connection a fresh DB). All tests in this run share one DB file, but each
# test's `db` fixture isolates state by drop+create on a fresh engine.
_TMPDIR = tempfile.mkdtemp(prefix="cybershishya-test-base-")
os.environ.setdefault("DATABASE_DIR", _TMPDIR)
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_TMPDIR}/test_base.db")
os.environ.setdefault("JWT_SECRET", "test-only-secret-not-for-prod-use" * 2)

# Ensure the `app` package is importable regardless of CWD
HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.dirname(HERE)
if BACKEND not in sys.path:
    sys.path.insert(0, BACKEND)

import pytest  # noqa: E402

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.database import Base  # noqa: E402
from app.models.models import (  # noqa: E402,F401  -- import to register tables
    User,
    CTFChallenge,
    CTFSubmission,
    LearningPath,
    LearningPathChallenge,
    UserPathProgress,
    UserBadge,
    UserSkill,
    SolveEvent,
)


@pytest.fixture()
def db():
    """Fresh in-memory SQLite session per test."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    SessionTesting = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = SessionTesting()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


@pytest.fixture()
def make_user(db):
    """Factory for creating test users."""

    counter = {"n": 0}

    def _make(username: str | None = None) -> User:
        counter["n"] += 1
        n = counter["n"]
        u = User(
            username=username or f"user{n}",
            email=f"u{n}@test.local",
            hashed_password="x",  # tests don't use auth
            is_admin=False,
            xp=0,
            rank="Script Kiddie",
            streak_days=0,
        )
        db.add(u)
        db.commit()
        db.refresh(u)
        return u

    return _make


@pytest.fixture()
def make_path(db):
    """Factory for creating a learning path with N challenges + LearningPathChallenge rows."""

    counter = {"n": 0}

    def _make(name: str, num_challenges: int = 3, category: str = "web") -> tuple[LearningPath, list[CTFChallenge]]:
        counter["n"] += 1
        n = counter["n"]
        path = LearningPath(
            name=f"{name}-{n}",
            description=f"test path {name}",
            difficulty="beginner",
            category=category,
            estimated_hours=5,
            is_active=True,
        )
        db.add(path)
        db.commit()
        db.refresh(path)

        challenges: list[CTFChallenge] = []
        for i in range(num_challenges):
            ch = CTFChallenge(
                title=f"{name} Challenge {i + 1}",
                description=f"step {i + 1}",
                difficulty="L1",
                flag=f"FLAG{{path_{n}_step_{i + 1}}}",
                points=100,
                category=category,
                state="published",
            )
            db.add(ch)
            db.commit()
            db.refresh(ch)

            db.add(
                LearningPathChallenge(
                    path_id=path.id,
                    challenge_id=ch.id,
                    order=i + 1,
                )
            )
            challenges.append(ch)

        db.commit()
        return path, challenges

    return _make


def enroll(db, user: User, path: LearningPath) -> UserPathProgress:
    """Helper to create a UserPathProgress row."""
    upp = UserPathProgress(user_id=user.id, path_id=path.id, current_challenge_order=1)
    db.add(upp)
    db.commit()
    db.refresh(upp)
    return upp


def solve(db, user: User, challenge: CTFChallenge) -> CTFSubmission:
    """Helper to record a correct submission against a challenge."""
    sub = CTFSubmission(
        user_id=user.id,
        challenge_id=challenge.id,
        submitted_flag=challenge.flag,
        is_correct=True,
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub
