import logging
import os
import random
import socket
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import List

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.flag import mint_flag, mint_lab_flags
from app.database import get_db
from app.models.models import Lab, User
from app.routes.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/labs", tags=["labs"])
limiter = Limiter(key_func=get_remote_address)

# ── Online-hosting config ────────────────────────────────────────────────────
LAB_BASE_DOMAIN = os.environ.get("LAB_BASE_DOMAIN", "")  # e.g. "labs.cybershishya.example.com"
CADDY_ADMIN_URL = os.environ.get("CADDY_ADMIN_URL", "")  # e.g. "http://caddy:2019"

# Flag slot definitions per lab type — keep in sync with the labs themselves.
# vuln-lab embeds 3 distinct flags; llm-lab has just one.
LAB_FLAG_SLOTS: dict[str, list[str]] = {
    "vuln-lab": ["sql", "upload", "panel"],
    "llm-lab": ["main"],
}

# Resolve labs/ relative to the repo root (backend/app/routes/labs.py → ../../../labs)
LAB_ROOT = Path(
    os.environ.get(
        "LAB_ROOT",
        str(Path(__file__).resolve().parents[3] / "labs"),
    )
)

LAB_SPECS = {
    "vuln-lab": {
        "dir": LAB_ROOT / "vuln_app",
        "cmd": [sys.executable, "app.py"],
        "default_image": "vuln-lab:latest",
    },
    "llm-lab": {
        "dir": LAB_ROOT / "llm_lab",
        "cmd": [sys.executable, "-m", "uvicorn", "app:app", "--host", "0.0.0.0"],
        "default_image": "llm-lab:latest",
        "extra_port_flag": True,  # uvicorn needs --port N
    },
}


def _free_port() -> int:
    """Pick an OS-assigned free TCP port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _start_subprocess_lab(lab_type: str, port: int, extra_env: dict | None = None) -> str | None:
    """Spawn the lab as a local Python subprocess. Returns 'pid-<n>' or None."""
    spec = LAB_SPECS.get(lab_type)
    if not spec:
        return None
    lab_dir: Path = spec["dir"]
    if not lab_dir.exists():
        logger.warning("lab dir missing: %s", lab_dir)
        return None

    cmd = list(spec["cmd"])
    if spec.get("extra_port_flag"):
        cmd += ["--port", str(port)]

    env = os.environ.copy()
    env["PORT"] = str(port)
    if extra_env:
        env.update(extra_env)

    creationflags = 0
    if os.name == "nt":
        # Windows: own process group so we can terminate cleanly
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP  # type: ignore[attr-defined]

    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(lab_dir),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creationflags,
        )
    except Exception as e:
        logger.exception("subprocess lab spawn failed: %s", e)
        return None

    logger.info("subprocess lab %s started: pid=%d port=%d", lab_type, proc.pid, port)
    return f"pid-{proc.pid}"


def _caddy_route_id(lab_id: int) -> str:
    return f"cybershishya-lab-{lab_id}"


def _caddy_register_lab(lab_id: int, port: int, subdomain: str) -> bool:
    """Register a per-lab subdomain → 127.0.0.1:<port> route via Caddy admin
    API. No-op if CADDY_ADMIN_URL is unset (dev / single-node deploy).

    Returns True on success, False on any failure. We never raise — lab
    spawn must succeed even if the dynamic routing layer is down; the user
    can still hit the lab on its host port.
    """
    if not CADDY_ADMIN_URL or not LAB_BASE_DOMAIN:
        return False
    route_id = _caddy_route_id(lab_id)
    host = f"{subdomain}.{LAB_BASE_DOMAIN}"
    payload = {
        "@id": route_id,
        "match": [{"host": [host]}],
        "handle": [
            {
                "handler": "reverse_proxy",
                "upstreams": [{"dial": f"127.0.0.1:{port}"}],
            }
        ],
        "terminal": True,
    }
    # Caddy admin API: POST appends a route to the configured server group.
    # Path is /config/apps/http/servers/labs/routes -- assumes the Caddyfile
    # has a server named "labs" handling *.labs.<domain>. With our template
    # the implicit server name follows; if your Caddyfile uses a different
    # name set CADDY_LAB_ROUTES_PATH env var to override.
    routes_path = os.environ.get(
        "CADDY_LAB_ROUTES_PATH",
        "/config/apps/http/servers/srv0/routes",
    )
    url = f"{CADDY_ADMIN_URL.rstrip('/')}{routes_path}"
    try:
        with httpx.Client(timeout=5.0) as client:
            r = client.post(url, json=payload)
        if r.status_code >= 400:
            logger.warning("caddy register failed: %d %s", r.status_code, r.text[:200])
            return False
        logger.info("caddy registered lab-%d at %s -> 127.0.0.1:%d", lab_id, host, port)
        return True
    except Exception as e:
        logger.warning("caddy register exception (%s); lab will only be reachable on host port", e)
        return False


def _caddy_deregister_lab(lab_id: int) -> bool:
    if not CADDY_ADMIN_URL:
        return False
    route_id = _caddy_route_id(lab_id)
    url = f"{CADDY_ADMIN_URL.rstrip('/')}/id/{route_id}"
    try:
        with httpx.Client(timeout=5.0) as client:
            r = client.delete(url)
        return r.status_code < 400
    except Exception as e:
        logger.warning("caddy deregister exception: %s", e)
        return False


def _stop_subprocess_lab(container_id: str) -> bool:
    if not container_id or not container_id.startswith("pid-"):
        return False
    try:
        pid = int(container_id.removeprefix("pid-"))
    except ValueError:
        return False
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        else:
            os.kill(pid, 15)
        return True
    except Exception:
        return False


# ── Schemas ──────────────────────────────────────────────────────────────────

class StartLabRequest(BaseModel):
    lab_type: str = "vuln-lab"
    challenge_id: int | None = None  # ties this spawn to a specific challenge for flag minting


class StopLabRequest(BaseModel):
    lab_id: int


class LabResponse(BaseModel):
    id: int
    user_id: int
    container_id: str | None
    lab_type: str
    status: str
    port: int | None
    subdomain: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class StartLabResponse(BaseModel):
    lab_url: str
    lab_id: int


# ── Routes ───────────────────────────────────────────────────────────────────

@router.post("/start", response_model=StartLabResponse)
@limiter.limit("5/minute")
def start_lab(
    req: StartLabRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if req.lab_type not in LAB_SPECS:
        raise HTTPException(status_code=400, detail=f"unknown lab_type '{req.lab_type}'")

    port = _free_port()
    container_id: str | None = None

    # Insert the Lab row early so we have an ID to seed the HMAC flag.
    # We update container_id, subdomain, expected_flag below once known.
    lab = Lab(
        user_id=current_user.id,
        container_id=None,
        lab_type=req.lab_type,
        status="running",
        port=port,
    )
    db.add(lab)
    db.commit()
    db.refresh(lab)

    # Mint per-spawn flags. challenge_id is optional (legacy / standalone
    # lab launches use 0). The slots map to env-var names the lab apps read.
    challenge_id = req.challenge_id or 0
    slots = LAB_FLAG_SLOTS.get(req.lab_type, [])
    flag_env = {}
    if slots:
        slot_flags = mint_lab_flags(current_user.id, challenge_id, lab.id, slots)
        for slot, flag in slot_flags.items():
            # FLAG_SQL, FLAG_UPLOAD, FLAG_PANEL, FLAG_MAIN
            flag_env[f"FLAG_{slot.upper()}"] = flag
        # Single canonical FLAG var for legacy / single-flag labs
        flag_env["FLAG"] = slot_flags[slots[0]]
        # Track the primary flag on the Lab row for /ctf/submit-flag matching
        lab.expected_flag = slot_flags[slots[0]]

    # 1) Try Docker first (production path)
    try:
        import docker
        client = docker.from_env()
        client.ping()
        image = LAB_SPECS[req.lab_type]["default_image"]

        # Network selection: in prod we attach to a dedicated bridge that has
        # no route to postgres/socket-proxy. In dev (LAB_NETWORK unset) we
        # let docker pick the default bridge.
        lab_network = os.environ.get("LAB_NETWORK") or None
        net_kwargs = {"network": lab_network} if lab_network else {}

        container = client.containers.run(
            image,
            detach=True,
            ports={"80/tcp": ("127.0.0.1", port)},  # bind to loopback only — Caddy proxies
            environment=flag_env,
            labels={
                "cyberrange": "true",
                "user_id": str(current_user.id),
                "lab_type": req.lab_type,
                "lab_id": str(lab.id),
            },
            # ── Hardening ────────────────────────────────────────────────
            # cap_drop=ALL: lab containers don't need any Linux capabilities;
            #   removes path to most container-escape primitives.
            # read_only=True: rootfs is immutable; vulnerable lab can be
            #   pwned but the attacker can't persist a webshell to disk.
            # tmpfs={'/tmp': '...', '/uploads': '...'}: writable areas the
            #   lab apps actually need (file uploads, sqlite WAL files).
            #   Per-container — torn down with the container.
            # mem_limit / pids_limit / cpus: prevents fork-bombs and
            #   memory-exhaustion griefing of the host.
            # security_opt=no-new-privileges: blocks setuid escalation.
            # security_opt=seccomp=...: default profile blocks ~50 syscalls
            #   commonly abused for kernel exploitation.
            cap_drop=["ALL"],
            read_only=True,
            tmpfs={
                "/tmp": "size=64m,mode=1777",
                "/uploads": "size=32m,mode=0755",   # vuln-lab file upload
                "/run": "size=8m,mode=0755",
            },
            mem_limit="256m",
            memswap_limit="256m",   # disable swap → memory limit is hard
            pids_limit=100,
            cpu_quota=50_000,        # 50% of one core
            security_opt=[
                "no-new-privileges:true",
                # Default seccomp is fine; explicit for clarity.
                "seccomp=default",
            ],
            # No log driver = default, container logs go to docker daemon.
            # 10MB cap with rotation keeps disk bounded if a lab spams logs.
            log_config={"type": "json-file", "config": {"max-size": "10m", "max-file": "2"}},
            **net_kwargs,
        )
        container_id = container.id
        logger.info("docker lab %s started: %s", req.lab_type, container_id[:12])
    except Exception as docker_err:
        logger.info("docker unavailable (%s); falling back to subprocess", docker_err.__class__.__name__)
        # 2) Subprocess fallback — spawns the lab app as a local Python process.
        # Pass minted flags via env so the lab process picks them up.
        container_id = _start_subprocess_lab(req.lab_type, port, extra_env=flag_env)

    if not container_id:
        # Roll back the empty Lab row
        db.delete(lab)
        db.commit()
        raise HTTPException(
            status_code=500,
            detail=f"failed to start lab '{req.lab_type}': neither Docker nor subprocess fallback succeeded",
        )

    # Compute subdomain + persist
    subdomain = f"lab-{lab.id}"
    lab.container_id = container_id
    lab.subdomain = subdomain
    db.commit()
    db.refresh(lab)

    # Best-effort dynamic Caddy registration (no-op in dev)
    public_url: str
    if _caddy_register_lab(lab.id, port, subdomain) and LAB_BASE_DOMAIN:
        public_url = f"https://{subdomain}.{LAB_BASE_DOMAIN}"
    else:
        # Local-dev fallback: direct host port
        public_url = f"http://localhost:{port}"

    return StartLabResponse(lab_url=public_url, lab_id=lab.id)


@router.post("/stop")
@limiter.limit("10/minute")
def stop_lab(
    req: StopLabRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lab = db.query(Lab).filter(Lab.id == req.lab_id, Lab.user_id == current_user.id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")
    if lab.status == "stopped":
        raise HTTPException(status_code=400, detail="Lab already stopped")

    if lab.container_id and lab.container_id.startswith("pid-"):
        _stop_subprocess_lab(lab.container_id)
    else:
        try:
            import docker
            client = docker.from_env()
            container = client.containers.get(lab.container_id)
            container.stop()
            container.remove()
        except Exception:
            pass

    # Best-effort dynamic Caddy deregistration (no-op in dev)
    _caddy_deregister_lab(lab.id)

    lab.status = "stopped"
    db.commit()
    db.refresh(lab)

    return {"message": "Lab stopped", "lab_id": lab.id}


@router.get("/list", response_model=List[LabResponse])
def list_labs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    labs = db.query(Lab).filter(Lab.user_id == current_user.id).order_by(Lab.created_at.desc()).all()
    return labs
