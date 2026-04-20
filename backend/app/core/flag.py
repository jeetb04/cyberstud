"""HMAC-based per-user lab flag minting.

Why per-user flags?
- A single static flag baked into the lab source means user A can take a
  screenshot and post it; users B-Z can submit it without ever attempting
  the challenge.
- An HMAC of (user_id, challenge_id, lab_id) gives every spawn a unique
  flag. The server stores the expected value on the Lab row (plain string,
  never sent to the client) and `submit-flag` verifies against it.

Determinism:
- The mint is purely a function of MASTER_FLAG_SECRET + the three IDs.
- Same inputs always yield the same flag, so retries / parallel spawns by
  the same user for the same challenge are safe.
- Different lab spawns (lab_id differs) yield different flags. This is
  intentional: a flag minted in one spawn doesn't carry to the next, so
  even leaks within a tenant don't compromise future spawns.

Security:
- MASTER_FLAG_SECRET MUST be at least 32 random bytes. generate-secrets.sh
  uses `openssl rand -hex 32` which yields 64 hex chars (256 bits).
- Truncating the HMAC output to 16 hex chars (64 bits) is fine for flag
  uniqueness — collision probability across the platform's lifetime is
  negligible for any realistic user count.
"""

import hmac
import hashlib
import os
from typing import Optional


def _master_secret() -> bytes:
    secret = os.environ.get("MASTER_FLAG_SECRET")
    if not secret:
        # In dev / first-boot, fall back to a deterministic-but-clearly-test
        # secret so labs still spawn. Production secrets-generator wires the
        # real value in.
        secret = "dev-only-master-flag-secret-DO-NOT-USE-IN-PROD"
    return secret.encode("utf-8")


def mint_flag(user_id: int, challenge_id: int, lab_id: int, slot: Optional[str] = None) -> str:
    """Return a flag of the form FLAG{<16-hex>}. `slot` lets one lab embed
    multiple distinct flags (e.g. vuln-lab has SQL, upload, and panel flags
    that should differ within a single spawn)."""
    msg = f"{user_id}:{challenge_id}:{lab_id}"
    if slot:
        msg += f":{slot}"
    digest = hmac.new(_master_secret(), msg.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"FLAG{{{digest[:16]}}}"


def mint_lab_flags(user_id: int, challenge_id: int, lab_id: int, slots: list[str]) -> dict[str, str]:
    """Mint a dict of {slot_name: flag} for labs that need multiple flags."""
    return {slot: mint_flag(user_id, challenge_id, lab_id, slot=slot) for slot in slots}
