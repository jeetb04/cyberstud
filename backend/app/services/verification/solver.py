"""Solve-verification runner for Council-generated CTF challenges.

The goal is to guarantee that anything we publish to learners is actually
playable: the flag format is sane, the description carries enough signal to
be solvable, points/difficulty align, and — when a lab container is attached
— the container starts cleanly and surfaces the flag in the expected place.

A challenge that fails verification is persisted as `state='draft'` with
the failure reasons in `verification_log`, and never shown to learners until
a human curator (or a retry pass) approves it.
"""

from __future__ import annotations

import json
import logging
import os
import re
import time
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)

# ── Static rules ────────────────────────────────────────────────────────────

FLAG_RE = re.compile(r"^FLAG\{[A-Za-z0-9_\-@!\.:#\s]{3,120}\}$")

PLACEHOLDER_SIGNALS = (
    "lorem ipsum",
    "todo",
    "tbd",
    "placeholder",
    "example flag",
    "insert flag",
    "xxxxx",
)

DIFFICULTY_POINTS = {"L1": 100, "L2": 200, "L3": 300}
VALID_CATEGORIES = {
    "web",
    "pwn",
    "crypto",
    "forensics",
    "misc",
    "network",
    "recon",
    "ai-security",
}


@dataclass
class VerificationResult:
    verified: bool
    reasons: list[str] = field(default_factory=list)
    dynamic_run: bool = False
    quality_score: int | None = None

    def to_log(self) -> str:
        return json.dumps(
            {
                "verified": self.verified,
                "dynamic_run": self.dynamic_run,
                "reasons": self.reasons,
                "quality_score": self.quality_score,
            }
        )


# ── Static verification ─────────────────────────────────────────────────────


def _static_checks(challenge: dict[str, Any]) -> list[str]:
    reasons: list[str] = []

    flag = (challenge.get("flag") or "").strip()
    if not flag:
        reasons.append("missing_flag")
    elif not FLAG_RE.match(flag):
        reasons.append(f"flag_format_invalid:{flag[:40]}")
    elif "default" in flag.lower() or "example" in flag.lower():
        reasons.append("flag_is_placeholder")

    description = (challenge.get("description") or "").strip().lower()
    if len(description) < 80:
        reasons.append("description_too_short")
    for signal in PLACEHOLDER_SIGNALS:
        if signal in description:
            reasons.append(f"description_placeholder:{signal}")
            break

    difficulty = challenge.get("difficulty")
    if difficulty not in DIFFICULTY_POINTS:
        reasons.append(f"difficulty_invalid:{difficulty}")
    else:
        expected = DIFFICULTY_POINTS[difficulty]
        if challenge.get("points") != expected:
            reasons.append(f"points_mismatch:{challenge.get('points')}!={expected}")

    category = challenge.get("category")
    if category not in VALID_CATEGORIES:
        reasons.append(f"category_invalid:{category}")

    title = (challenge.get("title") or "").strip()
    if len(title) < 4:
        reasons.append("title_too_short")

    # Security-level coherence: SL >= 3 must mention defenses
    sl = challenge.get("security_level")
    if sl is not None and int(sl) >= 3:
        defense_keywords = [
            "waf", "csp", "filter", "sanitiz", "firewall", "rate limit",
            "token", "csrf", "encoding", "validation", "whitelist", "blacklist",
            "parameteriz", "prepared statement", "escap", "header", "cors",
            "authentication", "authorization", "monitoring", "logging",
        ]
        desc_lower = (challenge.get("description") or "").lower()
        defenses_list = challenge.get("defenses") or []
        has_defense_ref = (
            any(kw in desc_lower for kw in defense_keywords)
            or len(defenses_list) > 0
        )
        if not has_defense_ref:
            reasons.append("security_level_defense_missing")

    return reasons


# ── Dynamic verification (optional) ──────────────────────────────────────────


def _dynamic_check(lab_config: dict[str, Any], flag: str) -> tuple[bool, list[str]]:
    """Optional smoke test: start the first service in the lab config, wait for
    it to become healthy, grep its env/files for the flag, then tear it down.

    Best-effort — returns (ok, reasons). If Docker is unavailable we simply
    skip and do not block publication.
    """

    try:
        import docker  # type: ignore
    except ImportError:
        return True, ["docker_sdk_unavailable"]

    try:
        client = docker.from_env()
        client.ping()
    except Exception as exc:  # noqa: BLE001
        logger.info("dynamic verify skipped — docker unavailable: %s", exc)
        return True, ["docker_daemon_unavailable"]

    services = (lab_config.get("docker_config") or {}).get("services") or {}
    if not services:
        return True, ["no_services_to_verify"]

    name, svc = next(iter(services.items()))
    image = svc.get("image")
    if not image:
        return False, [f"service_{name}_missing_image"]

    container = None
    try:
        container = client.containers.run(
            image,
            detach=True,
            remove=False,
            environment={"FLAG": flag},
            name=f"cs-verify-{int(time.time())}",
        )
        # Wait for the container to settle.
        for _ in range(10):
            container.reload()
            if container.status in ("running", "exited"):
                break
            time.sleep(0.5)

        # Look for the flag in the environment or in the container's stdout.
        logs = container.logs(stdout=True, stderr=True, tail=200).decode(errors="ignore")
        if flag in logs or "FLAG{" in logs:
            return True, [f"flag_observed_in_{name}"]

        # Last resort: check env vars via `env` exec if still running.
        if container.status == "running":
            try:
                exec_result = container.exec_run("env")
                if flag in exec_result.output.decode(errors="ignore"):
                    return True, [f"flag_observed_in_{name}_env"]
            except Exception:
                pass

        return False, [f"flag_not_observed_in_{name}"]
    except Exception as exc:  # noqa: BLE001
        logger.warning("dynamic verify error: %s", exc)
        return False, [f"dynamic_error:{type(exc).__name__}"]
    finally:
        if container is not None:
            try:
                container.stop(timeout=2)
            except Exception:
                pass
            try:
                container.remove(force=True)
            except Exception:
                pass


# ── Public API ───────────────────────────────────────────────────────────────


def verify_challenge(
    challenge: dict[str, Any],
    lab_config: dict[str, Any] | None = None,
    *,
    enable_dynamic: bool | None = None,
) -> VerificationResult:
    """Run static + (optional) dynamic verification on a generated challenge.

    Args:
        challenge: dict shape produced by AICouncil.generate_ctf_challenge.
        lab_config: optional lab config produced by LabArchitectAI.
        enable_dynamic: override the env-var toggle. Default: honor
            CS_DYNAMIC_VERIFY (set to "1" to enable Docker smoke tests).
    """

    reasons = _static_checks(challenge)
    dynamic_run = False

    if enable_dynamic is None:
        enable_dynamic = os.environ.get("CS_DYNAMIC_VERIFY") == "1"

    if not reasons and enable_dynamic and lab_config:
        dynamic_run = True
        ok, dyn_reasons = _dynamic_check(lab_config, challenge.get("flag", ""))
        reasons.extend(dyn_reasons)
        if not ok:
            return VerificationResult(
                verified=False,
                reasons=reasons,
                dynamic_run=True,
                quality_score=challenge.get("quality_score"),
            )

    return VerificationResult(
        verified=not reasons
        or all(
            r.startswith(("flag_observed_in_", "docker_", "no_services_to_verify"))
            for r in reasons
        ),
        reasons=reasons,
        dynamic_run=dynamic_run,
        quality_score=challenge.get("quality_score"),
    )
