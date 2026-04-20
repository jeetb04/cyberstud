"""Operator-only CLI to provision or promote an admin user.

This is the OUT-OF-BAND escape hatch that lets the operator bootstrap or
recover admin access. It deliberately bypasses the public /auth/register
policy (12-char min, 3-of-4 categories) because:

  * Self-service signups via the API must enforce strong passwords —
    that's the threat model for anonymous internet users.
  * The operator running this script already has shell access to the host
    + database; they're authoritative. Forcing them to use a strong
    password here is theatre.

Use:
    cd backend
    python scripts/bootstrap_admin.py <username> <password> [--demote-others]

Idempotent:
  * If the user exists, it resets their password and sets is_admin=True.
  * If --demote-others is set, every OTHER admin is demoted to non-admin
    (useful after a credential incident — you keep yourself in, kick
    everyone else out).

Environment honoured:
  * DATABASE_URL / DATABASE_DIR — the script connects to whatever DB the
    backend is configured for.
"""

import argparse
import os
import sys
from pathlib import Path

# Ensure `app` is importable when run from anywhere
HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

# JWT_SECRET must be present at app.routes.auth import time. Set a benign
# placeholder if missing — this script never issues tokens, it only writes
# the users table, so the value is irrelevant beyond passing the boot check.
os.environ.setdefault(
    "JWT_SECRET",
    "bootstrap-script-placeholder-not-used-for-tokens-aaaaaaaaaaaaaaaaaaaa",
)

from app.database import SessionLocal, Base, engine  # noqa: E402
from app.models.models import User  # noqa: E402
from app.routes.auth import hash_password  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(description="Provision or promote an admin user.")
    p.add_argument("username")
    p.add_argument("password")
    p.add_argument("--email", default=None,
                   help="Email to set on create (default: <username>@local.cyberrange).")
    p.add_argument("--demote-others", action="store_true",
                   help="Demote every other existing admin to non-admin.")
    args = p.parse_args()

    if len(args.username) < 1 or len(args.username) > 50:
        print(f"ERROR: username length must be 1..50 (got {len(args.username)})", file=sys.stderr)
        return 2

    # Make sure tables exist (in case the script is run before the API has
    # ever booted on a fresh DB).
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == args.username).first()
        action = "updated"
        if user is None:
            user = User(
                username=args.username,
                email=args.email or f"{args.username}@local.cyberrange",
                hashed_password=hash_password(args.password),
                is_admin=True,
            )
            db.add(user)
            action = "created"
        else:
            user.hashed_password = hash_password(args.password)
            user.is_admin = True

        if args.demote_others:
            others = (
                db.query(User)
                .filter(User.is_admin == True, User.username != args.username)  # noqa: E712
                .all()
            )
            for o in others:
                o.is_admin = False
                print(f"  demoted: {o.username}")

        db.commit()
        db.refresh(user)
        print(f"OK: admin {action}: id={user.id} username={user.username} is_admin={user.is_admin}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
