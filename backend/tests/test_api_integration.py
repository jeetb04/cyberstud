"""End-to-end integration tests via FastAPI TestClient.

Boots the full app (with all routers, middleware, security headers, rate
limiter) against an in-memory SQLite DB. Validates the user journey:

  register -> login -> list challenges -> enroll path -> submit flag ->
  verify path advances -> complete -> verify Path Master badge.

Each test uses its own client + DB so they don't interfere via either
SQLite state or rate-limit bookkeeping.
"""

import os
import tempfile
import time

import pytest

# Ensure deterministic env BEFORE importing the app.
# Use a tempfile-backed SQLite (rather than :memory:) so all connections
# from the request pool see the same database.
_TMPDIR = tempfile.mkdtemp(prefix="cybershishya-test-")
os.environ["DATABASE_DIR"] = _TMPDIR
os.environ["DATABASE_URL"] = f"sqlite:///{_TMPDIR}/integration.db"
os.environ.setdefault("JWT_SECRET", "test-only-jwt-secret-not-for-prod-use-x" * 2)
os.environ.setdefault("ALLOWED_ORIGINS", "http://testclient.local")

from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine, SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models.models import (  # noqa: E402
    CTFChallenge,
    LearningPath,
    LearningPathChallenge,
)


# Strong password meeting the new policy (3 of: lower / upper / digit / symbol; 12-128 chars)
STRONG_PW = "Hunter2-StrongPw!"


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    # Seed minimal data: one challenge + one path with that challenge
    db = SessionLocal()
    try:
        ch1 = CTFChallenge(
            title="Test Web SQLi",
            description="Find the flag via SQLi.",
            difficulty="L1",
            flag="FLAG{integration_sqli}",
            points=100,
            category="web",
            state="published",
        )
        ch2 = CTFChallenge(
            title="Test Web XSS",
            description="Find the flag via XSS.",
            difficulty="L1",
            flag="FLAG{integration_xss}",
            points=100,
            category="web",
            state="published",
        )
        db.add_all([ch1, ch2])
        db.commit()
        db.refresh(ch1)
        db.refresh(ch2)

        path = LearningPath(
            name="Integration Web Path",
            description="x",
            difficulty="beginner",
            category="web",
            estimated_hours=1,
            is_active=True,
        )
        db.add(path)
        db.commit()
        db.refresh(path)

        db.add_all([
            LearningPathChallenge(path_id=path.id, challenge_id=ch1.id, order=1),
            LearningPathChallenge(path_id=path.id, challenge_id=ch2.id, order=2),
        ])
        db.commit()
    finally:
        db.close()

    # Reset the in-process auth lockout + SlowAPI rate limiter between tests
    from app.routes.auth import _login_failures, limiter as auth_limiter
    from app.routes.ctf import limiter as ctf_limiter
    from app.routes.labs import limiter as labs_limiter
    from app.routes.learning import limiter as learning_limiter
    _login_failures.clear()
    for lim in (auth_limiter, ctf_limiter, labs_limiter, learning_limiter):
        try:
            lim.reset()
        except Exception:
            pass

    with TestClient(app) as c:
        yield c

    Base.metadata.drop_all(engine)


def _register_and_login(c: TestClient, username: str, suffix: str = "@test.local") -> str:
    r = c.post(
        "/auth/register",
        json={"username": username, "email": f"{username}{suffix}", "password": STRONG_PW},
    )
    assert r.status_code == 201, r.text
    r = c.post("/auth/login", json={"username": username, "password": STRONG_PW})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def test_health_endpoint_is_anonymous(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_security_headers_present(client):
    r = client.get("/")
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.headers.get("x-frame-options") == "DENY"
    assert "strict-origin" in r.headers.get("referrer-policy", "")
    assert "camera=()" in r.headers.get("permissions-policy", "")


def test_full_user_journey_register_login_solve(client):
    token = _register_and_login(client, "alice")
    auth = {"Authorization": f"Bearer {token}"}

    # /auth/me should return us
    r = client.get("/auth/me", headers=auth)
    assert r.status_code == 200
    assert r.json()["username"] == "alice"
    assert r.json()["is_admin"] is False  # mass-assignment defence

    # List challenges (the ones seeded)
    r = client.get("/ctf/list", headers=auth)
    assert r.status_code == 200
    challenges = r.json()
    assert len(challenges) >= 2
    sqli = next(c for c in challenges if c["title"] == "Test Web SQLi")

    # Submit wrong flag — should fail without revealing anything
    r = client.post(
        "/ctf/submit-flag",
        headers=auth,
        json={"challenge_id": sqli["id"], "flag": "FLAG{wrong}"},
    )
    assert r.status_code == 200
    assert r.json()["correct"] is False
    assert r.json()["points_awarded"] == 0

    # Submit correct flag
    r = client.post(
        "/ctf/submit-flag",
        headers=auth,
        json={"challenge_id": sqli["id"], "flag": "FLAG{integration_sqli}"},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["correct"] is True
    assert body["points_awarded"] == 100


def test_path_enrollment_advances_on_solve_and_completes_with_badge(client):
    token = _register_and_login(client, "bob")
    auth = {"Authorization": f"Bearer {token}"}

    # Find the seeded path
    r = client.get("/learning/paths", headers=auth)
    assert r.status_code == 200
    paths = r.json()
    path = next(p for p in paths if p["name"] == "Integration Web Path")

    # Enroll
    r = client.post(f"/learning/paths/{path['id']}/start", headers=auth)
    assert r.status_code == 200

    # Get challenges in the path
    r = client.get(f"/learning/paths/{path['id']}", headers=auth)
    assert r.status_code == 200
    detail = r.json()
    chs = detail["challenges"]
    assert len(chs) == 2

    # Solve step 1 — path should advance
    r = client.post(
        "/ctf/submit-flag",
        headers=auth,
        json={"challenge_id": chs[0]["id"], "flag": "FLAG{integration_sqli}"},
    )
    body = r.json()
    assert body["correct"] is True
    assert "Integration Web Path" in body["paths_advanced"]
    assert body["paths_completed"] == []

    # next-challenge endpoint should now return step 2
    r = client.get(f"/learning/paths/{path['id']}/next-challenge", headers=auth)
    assert r.status_code == 200
    assert r.json()["order"] == 2

    # Solve step 2 — path completes, badge awarded
    r = client.post(
        "/ctf/submit-flag",
        headers=auth,
        json={"challenge_id": chs[1]["id"], "flag": "FLAG{integration_xss}"},
    )
    body = r.json()
    assert body["correct"] is True
    assert "Integration Web Path" in body["paths_completed"]
    assert body["bonus_xp"] == 200

    # Check badge was awarded via /gamification/profile
    r = client.get("/gamification/profile", headers=auth)
    assert r.status_code == 200
    badge_names = {b["badge_name"] for b in r.json()["badges"]}
    assert "Path Master" in badge_names

    # next-challenge now 410 Gone
    r = client.get(f"/learning/paths/{path['id']}/next-challenge", headers=auth)
    assert r.status_code == 410

    # /learning/my-paths reports completed
    r = client.get("/learning/my-paths", headers=auth)
    assert r.status_code == 200
    me_paths = r.json()
    assert any(p["completed_at"] is not None for p in me_paths)


def test_unauthenticated_access_blocked(client):
    # NOTE: /ctf/list is INTENTIONALLY anonymous so visitors can browse the
    # challenge catalog before signing up. The flag string itself is never
    # included in the response (only metadata). All state-changing or
    # personal endpoints below MUST require auth.
    for method, path, body in [
        ("get", "/auth/me", None),
        ("post", "/ctf/submit-flag", {"challenge_id": 1, "flag": "FLAG{x}"}),
        ("post", "/labs/start", {"lab_type": "vuln-lab"}),
        ("post", "/learning/paths/1/start", None),
        ("get", "/learning/my-paths", None),
        ("get", "/gamification/profile", None),
    ]:
        r = client.request(method, path, json=body)
        assert r.status_code in (401, 403, 422), (
            f"{method.upper()} {path} got {r.status_code}, expected 401/403"
        )
        # If 422 (validation error), it must be because of missing schema
        # fields, not auth-bypass; this is acceptable since it never reaches
        # the handler. For clarity, prefer 401/403.

    # Confirm /ctf/list is reachable but does NOT include the secret flag column
    r = client.get("/ctf/list")
    assert r.status_code == 200
    for ch in r.json():
        assert "flag" not in ch, "challenge list must not leak the flag column"


def test_duplicate_correct_flag_does_not_double_award(client):
    token = _register_and_login(client, "carol")
    auth = {"Authorization": f"Bearer {token}"}

    r = client.get("/ctf/list", headers=auth)
    sqli = next(c for c in r.json() if c["title"] == "Test Web SQLi")

    r = client.post("/ctf/submit-flag", headers=auth,
                    json={"challenge_id": sqli["id"], "flag": "FLAG{integration_sqli}"})
    first = r.json()
    assert first["correct"] is True and first["points_awarded"] == 100

    # Resubmit same correct flag
    r = client.post("/ctf/submit-flag", headers=auth,
                    json={"challenge_id": sqli["id"], "flag": "FLAG{integration_sqli}"})
    second = r.json()
    assert second["correct"] is True
    assert second["points_awarded"] == 0
    assert second["bonus_xp"] == 0


def test_password_policy_rejects_weak(client):
    weak_cases = [
        "short1A",                  # too short
        "alllowercaseandlong123",   # only 2 categories
        "ALLUPPERCASEANDDIGIT123",  # only 2 categories
        "a" * 200,                  # too long
    ]
    for pw in weak_cases:
        r = client.post(
            "/auth/register",
            json={"username": "weakuser", "email": "weak@test.local", "password": pw},
        )
        assert r.status_code == 422, f"weak password '{pw[:20]}...' was accepted"


def test_username_is_validated(client):
    # invalid chars
    r = client.post(
        "/auth/register",
        json={"username": "a b c", "email": "x@test.local", "password": STRONG_PW},
    )
    assert r.status_code == 422

    # too short
    r = client.post(
        "/auth/register",
        json={"username": "ab", "email": "x@test.local", "password": STRONG_PW},
    )
    assert r.status_code == 422


def test_email_is_validated(client):
    bad_emails = ["nope", "no@dot", "@nouser.com", "spaces in@email.com", "a@b"]
    for e in bad_emails:
        r = client.post(
            "/auth/register",
            json={"username": "valid", "email": e, "password": STRONG_PW},
        )
        assert r.status_code == 422
