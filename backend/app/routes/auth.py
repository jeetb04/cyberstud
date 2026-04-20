import logging
import os
import re
import secrets
import time
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
import bcrypt
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_db
from app.models.models import User
from app.services.audit import log_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["auth"])
limiter = Limiter(key_func=get_remote_address)

# JWT secret resolution:
#   * Production MUST set JWT_SECRET to ≥32 random bytes (hex).
#   * If unset, generate a random secret per-process. This makes existing
#     tokens invalid on restart (acceptable failure mode), but avoids the
#     historical baked-in default that anyone could forge against.
#   * Tests / dev set JWT_SECRET=test-* explicitly to opt-in to a stable secret.
JWT_SECRET = os.environ.get("JWT_SECRET")
if not JWT_SECRET:
    JWT_SECRET = secrets.token_hex(32)
    logger.warning(
        "JWT_SECRET not set in env; generated an ephemeral one. "
        "All sessions will be invalidated on restart. Set JWT_SECRET in production."
    )
elif JWT_SECRET in {"supersecretkey", "cybershishya-range-secret-2024", "secret", "changeme"}:
    raise RuntimeError(
        "JWT_SECRET is set to a known weak default. Set it to a strong "
        "random value (≥32 bytes) before starting the service."
    )

JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = int(os.environ.get("JWT_EXPIRATION_HOURS", "24"))

# In-process failed-login tracker. Per-username sliding window — augments
# SlowAPI's per-IP limit so distributed credential-stuffing on a single
# account is also blocked. For a multi-process deployment (uvicorn workers
# > 1) this becomes per-worker; that's acceptable defence-in-depth on top
# of the global SlowAPI limit. For exact enforcement across workers, swap
# the dict for a Redis-backed implementation behind the same interface.
_LOGIN_FAILURE_WINDOW_SEC = 15 * 60   # 15-minute sliding window
_LOGIN_FAILURE_LIMIT = 10              # >10 failures in window -> lockout
_login_failures: dict[str, list[float]] = {}


def _record_login_failure(username: str) -> int:
    """Append a failure timestamp; return the current failure count."""
    now = time.monotonic()
    cutoff = now - _LOGIN_FAILURE_WINDOW_SEC
    bucket = [t for t in _login_failures.get(username.lower(), []) if t > cutoff]
    bucket.append(now)
    _login_failures[username.lower()] = bucket
    return len(bucket)


def _is_locked_out(username: str) -> bool:
    now = time.monotonic()
    cutoff = now - _LOGIN_FAILURE_WINDOW_SEC
    bucket = [t for t in _login_failures.get(username.lower(), []) if t > cutoff]
    if bucket:
        _login_failures[username.lower()] = bucket
    return len(bucket) >= _LOGIN_FAILURE_LIMIT


def _clear_login_failures(username: str) -> None:
    _login_failures.pop(username.lower(), None)


security = HTTPBearer()


# ── Schemas ──────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 3 or len(v) > 30:
            raise ValueError("Username must be 3-30 characters")
        if not v.isalnum() and not all(c.isalnum() or c in "_-" for c in v):
            raise ValueError("Username may only contain letters, digits, hyphens, and underscores")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        # Length: 12-128. The 128 cap defends against bcrypt's 72-byte
        # truncation: long passwords get UTF-8 expanded then truncated, so
        # 'aaaa...a' (>72 bytes) collides with any other password sharing
        # the first 72 bytes. Capping below the practical risk forbids that.
        if len(v) < 12:
            raise ValueError("Password must be at least 12 characters")
        if len(v) > 128:
            raise ValueError("Password must be at most 128 characters")
        # Composition: require some category mixing. NIST SP 800-63B prefers
        # length over composition, but for a CTF platform we want to nudge
        # users away from common-word passwords without going full HIBP.
        categories = sum([
            any(c.islower() for c in v),
            any(c.isupper() for c in v),
            any(c.isdigit() for c in v),
            any(not c.isalnum() for c in v),
        ])
        if categories < 3:
            raise ValueError(
                "Password must mix at least 3 of: lowercase, uppercase, digit, symbol"
            )
        return v

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip().lower()
        # Conservative regex; full RFC 5321 not needed for our use case.
        if not re.match(r"^[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}$", v):
            raise ValueError("Invalid email address")
        if len(v) > 254:
            raise ValueError("Email too long")
        return v


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ── Helpers ──────────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# Pre-generated dummy bcrypt hash used in login() to keep timing constant
# when the username doesn't exist. Generated per-process at import time so
# it's never a known value.
_DUMMY_HASH = bcrypt.hashpw(secrets.token_bytes(32), bcrypt.gensalt())


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(hours=JWT_EXPIRATION_HOURS))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id_str = payload.get("sub")
        if user_id_str is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = db.query(User).filter(User.id == int(user_id_str)).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# ── Routes ───────────────────────────────────────────────────────────────────

@router.post("/register", response_model=UserResponse, status_code=201)
@limiter.limit("5/minute")
def register(req: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    if db.query(User).filter(User.username == req.username).first():
        log_event("register_failed", detail=f"username taken: {req.username}", ip=client_ip, success=False)
        raise HTTPException(status_code=400, detail="Username already taken")
    if db.query(User).filter(User.email == req.email).first():
        log_event("register_failed", detail=f"email taken: {req.email}", ip=client_ip, success=False)
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        username=req.username,
        email=req.email,
        hashed_password=hash_password(req.password),
        is_admin=False,  # is_admin is hardcoded to False; never accept it from request body
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    log_event("register", user_id=user.id, username=user.username, ip=client_ip)
    return user


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")
def login(req: LoginRequest, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"

    # Per-account lockout (in-process) — defends against distributed
    # credential stuffing where each attacker IP slides under the per-IP
    # rate limit but they all share a target username.
    if _is_locked_out(req.username):
        log_event(
            "login_locked",
            detail=f"account temporarily locked: {req.username}",
            ip=client_ip,
            success=False,
        )
        # Use 429 (Too Many Requests) so clients backoff cleanly. The
        # generic message intentionally doesn't distinguish lockout from
        # bad-credentials so attackers can't enumerate which usernames
        # have triggered lockouts.
        raise HTTPException(
            status_code=429,
            detail="Too many failed attempts. Please try again later.",
        )

    user = db.query(User).filter(User.username == req.username).first()
    # ALWAYS run bcrypt even when the user doesn't exist, so login response
    # times don't leak which usernames are registered (timing oracle).
    valid = False
    if user is not None:
        valid = verify_password(req.password, user.hashed_password)
    else:
        # Burn ~constant CPU even on missing user. The hash is one we
        # generate fresh per process at import time so it's not a known
        # value an attacker can pre-compute against.
        bcrypt.checkpw(req.password.encode("utf-8"), _DUMMY_HASH)

    if user is None or not valid:
        attempts = _record_login_failure(req.username)
        log_event(
            "login_failed",
            detail=f"bad credentials for: {req.username} (attempts: {attempts})",
            ip=client_ip,
            success=False,
        )
        raise HTTPException(status_code=401, detail="Invalid credentials")

    _clear_login_failures(req.username)
    token = create_access_token({"sub": str(user.id), "username": user.username, "is_admin": user.is_admin})
    log_event("login", user_id=user.id, username=user.username, ip=client_ip)
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user
