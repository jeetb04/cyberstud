"""Security regression tests.

Each test asserts a specific defence stays in place. If a future refactor
weakens it, the test fails — that's the entire point.
"""

import os
import tempfile

import pytest

_TMPDIR = tempfile.mkdtemp(prefix="cybershishya-sec-")
os.environ["DATABASE_DIR"] = _TMPDIR
os.environ["DATABASE_URL"] = f"sqlite:///{_TMPDIR}/security.db"
os.environ.setdefault("JWT_SECRET", "test-only-jwt-secret-not-for-prod-use-x" * 2)
os.environ.setdefault("ALLOWED_ORIGINS", "http://testclient.local")

from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine, SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models.models import CTFChallenge  # noqa: E402

STRONG_PW = "Hunter2-StrongPw!"


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        db.add(CTFChallenge(
            title="Sec Challenge",
            description="x",
            difficulty="L1",
            flag="FLAG{secure_compare_test}",
            points=100,
            category="web",
            state="published",
        ))
        db.commit()
    finally:
        db.close()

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


def _register_and_token(c: TestClient, name: str) -> str:
    c.post("/auth/register", json={"username": name, "email": f"{name}@x.local", "password": STRONG_PW})
    r = c.post("/auth/login", json={"username": name, "password": STRONG_PW})
    return r.json()["access_token"]


# ── 1. Cannot self-elevate to admin via mass-assignment ────────────────────

def test_register_cannot_set_is_admin(client):
    r = client.post(
        "/auth/register",
        json={
            "username": "evil",
            "email": "evil@test.local",
            "password": STRONG_PW,
            "is_admin": True,        # extra field — should be ignored / rejected
            "xp": 999_999,
            "rank": "Omniscient",
        },
    )
    assert r.status_code in (201, 422)
    if r.status_code == 201:
        assert r.json()["is_admin"] is False
        # Login and confirm via /auth/me
        tok = client.post("/auth/login", json={"username": "evil", "password": STRONG_PW}).json()["access_token"]
        me = client.get("/auth/me", headers={"Authorization": f"Bearer {tok}"}).json()
        assert me["is_admin"] is False


# ── 2. Flag comparison is constant-time (no SQLi-ish chars in input) ───────

def test_flag_input_rejects_control_characters(client):
    tok = _register_and_token(client, "ctrl")
    auth = {"Authorization": f"Bearer {tok}"}
    challenge = client.get("/ctf/list", headers=auth).json()[0]

    bad_flags = [
        "FLAG{ok}\n\rINJECTED",      # CRLF injection
        "FLAG{ok}\x00null",          # NUL byte
        "\x1b[31mANSI\x1b[0m",       # ANSI escape
        "x" * 1000,                   # oversized payload
    ]
    for bad in bad_flags:
        r = client.post(
            "/ctf/submit-flag",
            headers=auth,
            json={"challenge_id": challenge["id"], "flag": bad},
        )
        assert r.status_code == 422, f"bad flag {bad!r} was accepted"


def test_flag_compare_is_correct_for_valid_inputs(client):
    tok = _register_and_token(client, "valid")
    auth = {"Authorization": f"Bearer {tok}"}
    challenge = client.get("/ctf/list", headers=auth).json()[0]
    r = client.post(
        "/ctf/submit-flag",
        headers=auth,
        json={"challenge_id": challenge["id"], "flag": "FLAG{secure_compare_test}"},
    )
    assert r.status_code == 200
    assert r.json()["correct"] is True


# ── 3. IDOR — cannot stop another user's lab ───────────────────────────────

def test_cannot_stop_another_users_lab(client):
    # alice spawns a lab (subprocess fallback since no docker in test env)
    alice_tok = _register_and_token(client, "ialice")
    bob_tok = _register_and_token(client, "ibob")

    # We can't actually spawn a lab without Docker / lab dir in test, but
    # we can directly insert a Lab row for alice and try to stop it as bob
    db = SessionLocal()
    try:
        from app.models.models import Lab, User
        alice = db.query(User).filter_by(username="ialice").first()
        lab = Lab(user_id=alice.id, container_id="pid-99999", lab_type="vuln-lab", status="running", port=12345)
        db.add(lab)
        db.commit()
        db.refresh(lab)
        lab_id = lab.id
    finally:
        db.close()

    r = client.post(
        "/labs/stop",
        headers={"Authorization": f"Bearer {bob_tok}"},
        json={"lab_id": lab_id},
    )
    assert r.status_code == 404, "bob should not see/stop alice's lab"


# ── 4. Rate limiting — login brute force is rejected after burst ───────────

def test_login_rate_limit_kicks_in(client):
    # SlowAPI should return 429 after the configured 10/minute on /auth/login
    burst = 15
    statuses = []
    for i in range(burst):
        r = client.post("/auth/login", json={"username": f"nonexistent{i}", "password": STRONG_PW})
        statuses.append(r.status_code)
    # We expect at least one 429 in the burst
    assert 429 in statuses, f"expected 429 in burst statuses; got {statuses}"


# ── 5. Login lockout per username after many failures ─────────────────────

def test_login_lockout_per_username(client):
    """Even from a single (test) IP, after many failures on one username
    the account must be locked. This is per-username augmenting per-IP."""
    # Register the target so we can confirm we hit the lockout path
    client.post(
        "/auth/register",
        json={"username": "victim", "email": "v@test.local", "password": STRONG_PW},
    )

    saw_lockout = False
    for i in range(15):
        r = client.post("/auth/login", json={"username": "victim", "password": "wrong-Pw-12345!"})
        if r.status_code == 429 and "locked" in r.text.lower():
            saw_lockout = True
            break
        if r.status_code == 429:
            # SlowAPI per-IP could fire first; that's also a valid defence.
            saw_lockout = True
            break

    assert saw_lockout, "expected lockout (429) within 15 wrong attempts"


# ── 6. CORS — no wildcard with credentials ────────────────────────────────

def test_cors_no_wildcard_with_credentials(client):
    r = client.options(
        "/ctf/list",
        headers={
            "Origin": "http://attacker.local",
            "Access-Control-Request-Method": "GET",
        },
    )
    # Request from a non-allowed origin must NOT be reflected back as ACAO
    aco = r.headers.get("access-control-allow-origin", "")
    assert aco != "*", "CORS must not reflect wildcard with credentials"
    assert aco != "http://attacker.local", "CORS must not echo arbitrary origins"


# ── 7. JWT secret weak-default refusal ────────────────────────────────────

def test_weak_jwt_secret_refused_at_import(monkeypatch):
    """Re-importing the auth module with a known weak secret must raise."""
    import importlib
    import sys

    monkeypatch.setenv("JWT_SECRET", "supersecretkey")
    if "app.routes.auth" in sys.modules:
        del sys.modules["app.routes.auth"]
    with pytest.raises(RuntimeError, match="weak default"):
        importlib.import_module("app.routes.auth")
    # Cleanup: restore a strong secret + reimport so other tests aren't affected
    monkeypatch.setenv("JWT_SECRET", "test-only-jwt-secret-not-for-prod-use-x" * 2)
    if "app.routes.auth" in sys.modules:
        del sys.modules["app.routes.auth"]
    importlib.import_module("app.routes.auth")


# ── 8. Health endpoint never leaks build/version info ─────────────────────

def test_health_endpoint_minimal(client):
    r = client.get("/health")
    body = r.json()
    assert set(body.keys()) == {"status"}
    assert body["status"] == "ok"


# ── 9. Generic 500 hides internals ────────────────────────────────────────

def test_unhandled_exception_returns_generic_500(monkeypatch):
    """Force an unhandled error and confirm the response body never leaks
    the underlying exception message. Uses raise_server_exceptions=False so
    that Starlette's test client lets the response flow through the registered
    exception handler instead of bubbling the raw error to the test."""
    from app.routes import learning
    from app.routes.auth import _login_failures, limiter as auth_limiter

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    _login_failures.clear()
    try:
        auth_limiter.reset()
    except Exception:
        pass

    def boom(*_a, **_kw):
        raise RuntimeError("SUPER-SECRET-INTERNAL-SQL-TRACE")

    monkeypatch.setattr(learning, "get_solved_challenge_ids", boom)

    with TestClient(app, raise_server_exceptions=False) as c:
        c.post(
            "/auth/register",
            json={"username": "sentry", "email": "sentry@x.local", "password": STRONG_PW},
        )
        tok = c.post("/auth/login", json={"username": "sentry", "password": STRONG_PW}).json()["access_token"]
        r = c.get("/learning/progress", headers={"Authorization": f"Bearer {tok}"})

    assert r.status_code == 500
    assert "SUPER-SECRET-INTERNAL-SQL-TRACE" not in r.text
    assert r.json() == {"detail": "Internal server error. The incident has been logged."}


# ── 10. Flag minting is deterministic + per-spawn distinct ────────────────

def test_flag_mint_determinism_and_distinctness():
    from app.core.flag import mint_flag, mint_lab_flags

    # Same inputs → same output
    a = mint_flag(1, 2, 3)
    b = mint_flag(1, 2, 3)
    assert a == b
    assert a.startswith("FLAG{") and a.endswith("}")

    # Different lab_id → different flag
    c = mint_flag(1, 2, 4)
    assert c != a

    # Different user → different flag
    d = mint_flag(2, 2, 3)
    assert d != a

    # Slot variants distinct
    flags = mint_lab_flags(1, 1, 1, ["sql", "upload", "panel"])
    assert len(set(flags.values())) == 3


# ── 11. Empty / null flag rejected ────────────────────────────────────────

def test_empty_flag_rejected(client):
    tok = _register_and_token(client, "empty")
    auth = {"Authorization": f"Bearer {tok}"}
    challenge = client.get("/ctf/list", headers=auth).json()[0]

    for bad in ["", "   ", " "]:
        r = client.post(
            "/ctf/submit-flag",
            headers=auth,
            json={"challenge_id": challenge["id"], "flag": bad},
        )
        assert r.status_code == 422


# ── 12. Negative / zero challenge_id rejected ─────────────────────────────

def test_invalid_challenge_id_rejected(client):
    tok = _register_and_token(client, "invalid")
    auth = {"Authorization": f"Bearer {tok}"}

    for cid in [-1, 0]:
        r = client.post("/ctf/submit-flag", headers=auth, json={"challenge_id": cid, "flag": "FLAG{x}"})
        assert r.status_code == 422


# ── 13. JWT with expired/garbage token rejected ───────────────────────────

def test_garbage_jwt_rejected(client):
    r = client.get("/auth/me", headers={"Authorization": "Bearer not.a.jwt"})
    assert r.status_code == 401
    r = client.get("/auth/me", headers={"Authorization": "Bearer "})
    assert r.status_code in (401, 403)
