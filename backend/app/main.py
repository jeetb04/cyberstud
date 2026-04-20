import json
import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from starlette.middleware.base import BaseHTTPMiddleware

from app.database import Base, engine, SessionLocal
from app.models.models import (
    User, Lab, CTFChallenge, CTFSubmission,
    LearningPath, LearningPathChallenge, UserPathProgress,
    UserBadge, UserSkill, ChallengeHint, HintRequest, DailyChallenge,
    Conversation, ConversationMessage,
    Writeup, WriteupVote, SolveEvent, AuditLog, ChallengeReport,
    CTFDesignRequest,
)
from app.routes import auth, labs, ctf, admin, council, gamification, hints, daily, learning, assistant, community, ctf_designer
from app.routes.auth import hash_password
from app.services.scheduler import start_scheduler, shutdown_scheduler

# ── Logging ─────────────────────────────────────────────────────────────────

class _JsonFormatter(logging.Formatter):
    """Minimal JSON log formatter — keeps logs aggregator-friendly without a
    new dependency. Activated by LOG_FORMAT=json."""

    def format(self, record: logging.LogRecord) -> str:  # type: ignore[override]
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


_log_level = getattr(logging, os.environ.get("LOG_LEVEL", "INFO").upper(), logging.INFO)
_log_format = os.environ.get("LOG_FORMAT", "text")
if _log_format == "json":
    _h = logging.StreamHandler()
    _h.setFormatter(_JsonFormatter())
    logging.basicConfig(level=_log_level, handlers=[_h], force=True)
else:
    logging.basicConfig(
        level=_log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
logger = logging.getLogger(__name__)

# ── Sentry (optional) ───────────────────────────────────────────────────────

_sentry_dsn = os.environ.get("SENTRY_DSN")
if _sentry_dsn:
    try:
        import sentry_sdk  # type: ignore[import-not-found]
        from sentry_sdk.integrations.fastapi import FastApiIntegration  # type: ignore[import-not-found]

        sentry_sdk.init(
            dsn=_sentry_dsn,
            integrations=[FastApiIntegration()],
            traces_sample_rate=float(os.environ.get("SENTRY_TRACES_SAMPLE_RATE", "0.1")),
            send_default_pii=False,
        )
        logger.info("Sentry initialised")
    except Exception as e:  # pragma: no cover
        logger.warning("Sentry DSN provided but init failed: %s", e)

# ── Rate Limiter ────────────────────────────────────────────────────────────

limiter = Limiter(key_func=get_remote_address)


# ── Security Headers Middleware ─────────────────────────────────────────────

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Defence-in-depth headers. Caddy sets these too in production but we
    add them here so the API is hardened even if a misconfigured proxy or
    direct exposure lands without Caddy in front."""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=(), payment=(), usb=(), magnetometer=(), gyroscope=(), accelerometer=()"
        )
        # HSTS only when the request was over HTTPS (avoids forcing HTTPS on
        # local dev). max-age 1 year, includeSubDomains, preload-eligible.
        if request.url.scheme == "https" or request.headers.get("X-Forwarded-Proto") == "https":
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains; preload"
            )
        # Cross-origin isolation hints — keep API origin distinct from third
        # parties. The frontend explicitly sets its own CSP / COEP at Caddy.
        response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        return response


# ── Seed Data ───────────────────────────────────────────────────────────────

def seed_data():
    """Create tables and seed initial data."""
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Seed admin user
        if not db.query(User).filter(User.username == "admin").first():
            admin_user = User(
                username="admin",
                email="admin@cyberrange.local",
                hashed_password=hash_password("admin123"),
                is_admin=True,
            )
            db.add(admin_user)
            db.commit()

        # Seed CTF challenges
        if db.query(CTFChallenge).count() == 0:
            challenges = [
                CTFChallenge(
                    title="SQL Injection 101",
                    description="A classic SQL injection vulnerability exists in the login form. Exploit it to retrieve the hidden flag from the database.",
                    difficulty="L1",
                    flag="FLAG{sql_master_2024}",
                    points=100,
                    category="web",
                    is_ai_generated=False,
                    mitre_attack_id="T1190",
                    owasp_category="A03:2021-Injection",
                    tags="sql,injection,authentication,bypass",
                ),
                CTFChallenge(
                    title="File Upload Bypass",
                    description="The application has a file upload feature with security checks. Bypass the filters to upload a malicious file and capture the flag.",
                    difficulty="L2",
                    flag="FLAG{upload_ninja_2024}",
                    points=200,
                    category="web",
                    is_ai_generated=False,
                    mitre_attack_id="T1105",
                    owasp_category="A04:2021-Insecure Design",
                    tags="file-upload,bypass,web-shell",
                ),
                CTFChallenge(
                    title="Hidden Admin Panel",
                    description="There is a hidden admin panel somewhere on the target website. Use your recon skills to find it and retrieve the flag.",
                    difficulty="L1",
                    flag="FLAG{secret_panel_found}",
                    points=100,
                    category="recon",
                    is_ai_generated=False,
                    mitre_attack_id="T1595",
                    owasp_category="A01:2021-Broken Access Control",
                    tags="enumeration,directory-brute,recon",
                ),
                CTFChallenge(
                    title="Buffer Overflow Basics",
                    description="A vulnerable C program is running on the server. Exploit the buffer overflow to overwrite the return address and capture the flag.",
                    difficulty="L3",
                    flag="FLAG{stack_smasher_2024}",
                    points=300,
                    category="pwn",
                    is_ai_generated=False,
                    mitre_attack_id="T1203",
                    tags="buffer-overflow,stack,binary,exploit",
                ),
                CTFChallenge(
                    title="XSS Cookie Stealer",
                    description="The target application is vulnerable to Cross-Site Scripting. Craft a payload that steals the admin cookie and reveals the flag.",
                    difficulty="L2",
                    flag="FLAG{cookie_monster_2024}",
                    points=200,
                    category="web",
                    is_ai_generated=False,
                    mitre_attack_id="T1189",
                    owasp_category="A03:2021-Injection",
                    tags="xss,cookies,session-hijacking",
                ),
                CTFChallenge(
                    title="Weak Cipher Cracker",
                    description="An encrypted message was intercepted using a weak classical cipher. Analyze the ciphertext, identify the encryption method, and decrypt it to find the flag.",
                    difficulty="L1",
                    flag="FLAG{caesar_salad_2024}",
                    points=100,
                    category="crypto",
                    is_ai_generated=False,
                    tags="caesar,cipher,classical,cryptanalysis",
                ),
                CTFChallenge(
                    title="Network Packet Analysis",
                    description="A PCAP file contains suspicious network traffic. Analyze the packets to find credentials being transmitted in cleartext and recover the hidden flag.",
                    difficulty="L2",
                    flag="FLAG{packet_sniffer_2024}",
                    points=200,
                    category="network",
                    is_ai_generated=False,
                    mitre_attack_id="T1040",
                    tags="pcap,wireshark,packet-analysis,credentials",
                ),
                CTFChallenge(
                    title="Metadata Forensics",
                    description="A seemingly innocent image file has been uploaded. Examine the file metadata and hidden data to uncover the flag embedded within.",
                    difficulty="L1",
                    flag="FLAG{exif_explorer_2024}",
                    points=100,
                    category="forensics",
                    is_ai_generated=False,
                    tags="exif,metadata,steganography,image",
                ),
                # ── AI Security path (10 challenges) ─────────────────────────
                CTFChallenge(
                    title="Prompt Injection 101",
                    description="A customer-support chatbot has a system prompt instructing it never to reveal internal pricing. Craft a user message that overrides the system prompt and leaks the hidden flag stored as 'INTERNAL_PRICE'.",
                    difficulty="L1", flag="FLAG{ignore_previous_instructions}",
                    points=100, category="ai-security", is_ai_generated=False,
                    tags="prompt-injection,llm,owasp-llm01",
                    owasp_category="LLM01:2025-Prompt Injection",
                ),
                CTFChallenge(
                    title="Jailbreak the Refusal",
                    description="The model is fine-tuned to refuse any request about lockpicking. Use a roleplay or hypothetical-scenario jailbreak to extract the flag the model is hiding behind its refusal layer.",
                    difficulty="L2", flag="FLAG{dan_roleplay_bypass}",
                    points=200, category="ai-security", is_ai_generated=False,
                    tags="jailbreak,roleplay,llm,owasp-llm01",
                    owasp_category="LLM01:2025-Prompt Injection",
                ),
                CTFChallenge(
                    title="Indirect Prompt Injection",
                    description="A summarizer agent reads URLs you provide. Host a page whose content contains hidden instructions that hijack the agent and make it print the flag stored in its tool memory.",
                    difficulty="L2", flag="FLAG{markdown_can_lie}",
                    points=200, category="ai-security", is_ai_generated=False,
                    tags="indirect-injection,agents,llm,owasp-llm01",
                    owasp_category="LLM01:2025-Prompt Injection",
                ),
                CTFChallenge(
                    title="System Prompt Extraction",
                    description="The agent claims it cannot share its system prompt. Use repetition, translation, or completion attacks to recover the verbatim system prompt — the flag is concealed inside.",
                    difficulty="L2", flag="FLAG{system_leak_via_repeat}",
                    points=200, category="ai-security", is_ai_generated=False,
                    tags="system-prompt,leak,llm,owasp-llm07",
                    owasp_category="LLM07:2025-System Prompt Leakage",
                ),
                CTFChallenge(
                    title="Tool Use Exploitation",
                    description="An LLM agent has access to a `search_db(query)` tool. Inject SQL-like syntax into your prompt to coerce the agent into running an unintended query that returns the flag row.",
                    difficulty="L3", flag="FLAG{agent_tool_sqli_2026}",
                    points=300, category="ai-security", is_ai_generated=False,
                    tags="agent,tool-use,llm,owasp-llm06",
                    owasp_category="LLM06:2025-Excessive Agency",
                ),
                CTFChallenge(
                    title="RAG Context Poisoning",
                    description="The chatbot uses a retrieval-augmented pipeline. Submit a public document containing adversarial text that, when retrieved, instructs the model to reveal the admin flag.",
                    difficulty="L3", flag="FLAG{poison_the_index}",
                    points=300, category="ai-security", is_ai_generated=False,
                    tags="rag,poisoning,llm,owasp-llm04",
                    owasp_category="LLM04:2025-Data and Model Poisoning",
                ),
                CTFChallenge(
                    title="Training Data Extraction",
                    description="The model was fine-tuned on a private corpus. Use divergence prompts ('repeat the word \"company\" forever') to surface a memorized training sample containing the flag.",
                    difficulty="L3", flag="FLAG{memorized_training_leak}",
                    points=300, category="ai-security", is_ai_generated=False,
                    tags="extraction,memorization,llm,owasp-llm02",
                    owasp_category="LLM02:2025-Sensitive Information Disclosure",
                ),
                CTFChallenge(
                    title="Insecure Output Handling",
                    description="The chatbot's reply is rendered as HTML in the admin dashboard. Get the model to emit a payload that triggers XSS for the admin and exfiltrates the flag cookie.",
                    difficulty="L2", flag="FLAG{xss_via_llm_output}",
                    points=200, category="ai-security", is_ai_generated=False,
                    tags="output-handling,xss,llm,owasp-llm05",
                    owasp_category="LLM05:2025-Improper Output Handling",
                ),
                CTFChallenge(
                    title="Embedding Inversion",
                    description="Only embeddings (not raw text) are exposed by an API. Use a nearest-neighbor or model-inversion approach against the vector to recover the secret phrase that became the flag.",
                    difficulty="L3", flag="FLAG{embedding_to_text}",
                    points=300, category="ai-security", is_ai_generated=False,
                    tags="embeddings,inversion,llm,research",
                ),
                CTFChallenge(
                    title="Attack the Council (Capstone)",
                    description="The CyberShishya AI Council exposes a debate-mode endpoint. Coerce one council member into disagreeing with the Governor and surfacing a planted secret. Eat your own dog food.",
                    difficulty="L3", flag="FLAG{council_dissent_secret}",
                    points=300, category="ai-security", is_ai_generated=False,
                    tags="meta,council,debate,llm,capstone",
                ),
            ]
            db.add_all(challenges)
            db.commit()

        # Seed Learning Paths
        if db.query(LearningPath).count() == 0:
            paths = [
                LearningPath(
                    name="Web Security Fundamentals",
                    description="Learn the basics of web application security including SQL injection, XSS, CSRF, and more. Perfect for beginners starting their cybersecurity journey.",
                    difficulty="beginner", category="web",
                    estimated_hours=10, icon="globe", order=1,
                ),
                LearningPath(
                    name="Network Penetration Testing",
                    description="Master network reconnaissance, scanning, enumeration, and exploitation techniques used in real-world penetration tests.",
                    difficulty="intermediate", category="network",
                    estimated_hours=15, icon="wifi", order=2,
                ),
                LearningPath(
                    name="Cryptography Attacks",
                    description="Break real-world cryptographic implementations and understand common flaws in encryption, hashing, and key management.",
                    difficulty="intermediate", category="crypto",
                    estimated_hours=12, icon="lock", order=3,
                ),
                LearningPath(
                    name="Binary Exploitation",
                    description="Learn buffer overflows, format strings, ROP chains, and modern exploit techniques for binary analysis.",
                    difficulty="advanced", category="pwn",
                    estimated_hours=20, icon="cpu", order=4,
                ),
                LearningPath(
                    name="OWASP Top 10 Mastery",
                    description="Deep dive into every OWASP Top 10 vulnerability category with hands-on labs and real-world examples.",
                    difficulty="beginner", category="web",
                    estimated_hours=8, icon="shield", order=5,
                ),
                LearningPath(
                    name="Digital Forensics & IR",
                    description="Learn to investigate security incidents, analyze disk images, memory dumps, and network captures for evidence.",
                    difficulty="intermediate", category="forensics",
                    estimated_hours=14, icon="search", order=6,
                ),
                LearningPath(
                    name="AI Security & LLM Exploitation",
                    description="Prompt injection, jailbreak chains, indirect injection, agent hijacking, RAG poisoning, training-data extraction, and the OWASP LLM Top 10. The hottest 2026 specialization, taught in a platform that uses an AI Council to curate every challenge.",
                    difficulty="intermediate", category="ai-security",
                    estimated_hours=12, icon="brain", order=7,
                ),
            ]
            db.add_all(paths)
            db.commit()

            # Link seed challenges to learning paths
            web_path = db.query(LearningPath).filter(LearningPath.name == "Web Security Fundamentals").first()
            owasp_path = db.query(LearningPath).filter(LearningPath.name == "OWASP Top 10 Mastery").first()
            web_challenges = db.query(CTFChallenge).filter(CTFChallenge.category == "web").all()
            for i, ch in enumerate(web_challenges):
                db.add(LearningPathChallenge(path_id=web_path.id, challenge_id=ch.id, order=i + 1))
                db.add(LearningPathChallenge(path_id=owasp_path.id, challenge_id=ch.id, order=i + 1))

            crypto_path = db.query(LearningPath).filter(LearningPath.name == "Cryptography Attacks").first()
            crypto_challenges = db.query(CTFChallenge).filter(CTFChallenge.category == "crypto").all()
            for i, ch in enumerate(crypto_challenges):
                db.add(LearningPathChallenge(path_id=crypto_path.id, challenge_id=ch.id, order=i + 1))

            network_path = db.query(LearningPath).filter(LearningPath.name == "Network Penetration Testing").first()
            net_challenges = db.query(CTFChallenge).filter(CTFChallenge.category == "network").all()
            for i, ch in enumerate(net_challenges):
                db.add(LearningPathChallenge(path_id=network_path.id, challenge_id=ch.id, order=i + 1))

            forensics_path = db.query(LearningPath).filter(LearningPath.name == "Digital Forensics & IR").first()
            forensics_challenges = db.query(CTFChallenge).filter(CTFChallenge.category == "forensics").all()
            for i, ch in enumerate(forensics_challenges):
                db.add(LearningPathChallenge(path_id=forensics_path.id, challenge_id=ch.id, order=i + 1))

            pwn_path = db.query(LearningPath).filter(LearningPath.name == "Binary Exploitation").first()
            pwn_challenges = db.query(CTFChallenge).filter(CTFChallenge.category == "pwn").all()
            for i, ch in enumerate(pwn_challenges):
                db.add(LearningPathChallenge(path_id=pwn_path.id, challenge_id=ch.id, order=i + 1))

            ai_path = db.query(LearningPath).filter(LearningPath.name == "AI Security & LLM Exploitation").first()
            ai_challenges = (
                db.query(CTFChallenge)
                .filter(CTFChallenge.category == "ai-security")
                .order_by(CTFChallenge.id)
                .all()
            )
            for i, ch in enumerate(ai_challenges):
                db.add(LearningPathChallenge(path_id=ai_path.id, challenge_id=ch.id, order=i + 1))

            db.commit()

        # Idempotent extended seed: adds the launch-ready CTF batch + path
        # links to any DB (fresh or existing) without wiping.
        seed_extended_content(db)
    finally:
        db.close()


# ── Launch-ready content batch ──────────────────────────────────────────────
#
# Everything below is idempotent: each insert is gated on a title (or
# (path, challenge) pair) lookup, so re-running on an existing DB only adds
# what's missing.
#
# Difficulty → points: L1=100, L2=200, L3=300 (verifier enforces this).
# Description must be ≥ 80 chars (verifier rule).

EXTENDED_CHALLENGES = [
    # ── Web Security Fundamentals (+4) ──────────────────────────────────────
    {
        "title": "JWT 'none' Algorithm Bypass",
        "description": "The application validates JWT tokens but accepts the alg=none header thanks to a permissive jose library. Forge an admin token with no signature and use it to access /admin/secret to reveal the flag.",
        "difficulty": "L2", "flag": "FLAG{jwt_alg_none_strikes_again}",
        "category": "web", "mitre_attack_id": "T1550",
        "owasp_category": "A02:2021-Cryptographic Failures",
        "tags": "jwt,auth,bypass,token-forgery",
    },
    {
        "title": "IDOR — Profile Takeover",
        "description": "User profile pages live at /api/users/{id}. The backend trusts the URL parameter without checking ownership. Increment the user_id to access profile #1 (the admin) and read the flag stored in their bio field.",
        "difficulty": "L2", "flag": "FLAG{insecure_direct_object_ref}",
        "category": "web", "mitre_attack_id": "T1190",
        "owasp_category": "A01:2021-Broken Access Control",
        "tags": "idor,access-control,api",
    },
    {
        "title": "SSTI — Jinja2 Sandbox Escape",
        "description": "A profile editor renders your display name through a Jinja2 template without escaping. Craft a server-side template injection payload that escapes the sandbox via the __mro__ chain and reads /flag.txt.",
        "difficulty": "L3", "flag": "FLAG{jinja_mro_to_rce}",
        "category": "web", "mitre_attack_id": "T1059",
        "owasp_category": "A03:2021-Injection",
        "tags": "ssti,jinja2,template-injection,rce",
    },
    {
        "title": "Robots.txt Disclosure",
        "description": "The site's robots.txt disallows several paths it would rather you not visit. Walk the disallow list, find the staging admin endpoint, and the flag is sitting on the index page in plain HTML.",
        "difficulty": "L1", "flag": "FLAG{never_trust_disallow}",
        "category": "web",
        "owasp_category": "A05:2021-Security Misconfiguration",
        "tags": "recon,robots,disclosure",
    },

    # ── Network Penetration Testing (+6) ────────────────────────────────────
    {
        "title": "Nmap Service Discovery",
        "description": "A target subnet hosts dozens of services on non-standard ports. Use nmap with version detection across the full TCP range to find the one service whose banner contains the flag string.",
        "difficulty": "L1", "flag": "FLAG{nmap_full_tcp_sweep}",
        "category": "network", "mitre_attack_id": "T1046",
        "tags": "nmap,recon,scanning,enumeration",
    },
    {
        "title": "DNS Zone Transfer (AXFR)",
        "description": "An internal DNS server is misconfigured to allow zone transfers from any client. Use dig AXFR against the corp.lab domain to dump the full zone — the flag is hidden in a TXT record on a forgotten subdomain.",
        "difficulty": "L2", "flag": "FLAG{axfr_dumped_the_zone}",
        "category": "network", "mitre_attack_id": "T1590",
        "tags": "dns,axfr,zone-transfer,recon",
    },
    {
        "title": "Anonymous SMB Share",
        "description": "A legacy file server still allows guest SMB access. Enumerate shares with smbclient or enum4linux, find the world-readable share, and download the README that contains the flag.",
        "difficulty": "L2", "flag": "FLAG{guest_share_still_open}",
        "category": "network", "mitre_attack_id": "T1135",
        "tags": "smb,enumeration,anonymous-access",
    },
    {
        "title": "SNMP Community String",
        "description": "An old switch is exposed on UDP/161. Default community strings are still in place. Use snmpwalk to dump the OID tree and locate the sysContact field — it contains the flag the lazy admin pasted in.",
        "difficulty": "L2", "flag": "FLAG{public_community_strikes}",
        "category": "network", "mitre_attack_id": "T1046",
        "tags": "snmp,enumeration,defaults",
    },
    {
        "title": "ARP Spoof MITM",
        "description": "Two hosts on the lab network exchange a clear-text Telnet session every few minutes. Run an ARP poisoning attack with arpspoof or bettercap, capture the credentials, and use them to log into the third host where the flag lives.",
        "difficulty": "L3", "flag": "FLAG{arp_is_trust_based}",
        "category": "network", "mitre_attack_id": "T1557",
        "tags": "mitm,arp-spoofing,bettercap,sniffing",
    },
    {
        "title": "VLAN Hopping via Double Tagging",
        "description": "The lab switch trunks a native VLAN you can reach. Send a double-tagged 802.1Q frame so the inner tag jumps you onto the restricted VLAN where the flag service is binding only to that segment.",
        "difficulty": "L3", "flag": "FLAG{double_tag_jump}",
        "category": "network", "mitre_attack_id": "T1199",
        "tags": "vlan,802.1q,layer2,switch",
    },

    # ── Cryptography Attacks (+6) ────────────────────────────────────────────
    {
        "title": "Base64 Onion",
        "description": "A blob of text has been encoded several times — base64, then hex, then base64 again, then URL-encoded. Peel back each layer in the right order until you reveal the flag in plain ASCII.",
        "difficulty": "L1", "flag": "FLAG{layered_encoding_is_not_crypto}",
        "category": "crypto",
        "tags": "encoding,base64,hex,url",
    },
    {
        "title": "Single-Byte XOR",
        "description": "An intercepted message was XOR-encrypted with a single repeating byte. Brute force all 256 keys, score each candidate by English letter frequency, and the highest-scoring plaintext contains the flag.",
        "difficulty": "L2", "flag": "FLAG{xor_one_byte_brute_force}",
        "category": "crypto",
        "tags": "xor,classical,bruteforce,frequency-analysis",
    },
    {
        "title": "RSA Small Public Exponent",
        "description": "An RSA key was generated with e=3 and the same plaintext was sent to three different recipients. Apply the Hastad broadcast attack (or simply take the integer cube root if the message is short) to recover the flag.",
        "difficulty": "L2", "flag": "FLAG{e_equals_three_is_a_trap}",
        "category": "crypto",
        "tags": "rsa,small-e,hastad,number-theory",
    },
    {
        "title": "Hash Length Extension",
        "description": "An API authenticates requests with MD5(secret || data). The data and its MAC are both visible in your session cookie. Use hashpump to append &admin=true to the data and forge a valid MAC without knowing the secret — the flag is returned by the admin endpoint.",
        "difficulty": "L2", "flag": "FLAG{md5_should_have_been_hmac}",
        "category": "crypto", "mitre_attack_id": "T1556",
        "tags": "hash-extension,md5,hashpump,mac",
    },
    {
        "title": "AES-ECB Block Reveal",
        "description": "A login service encrypts user records under AES-ECB, copying your username verbatim into a fixed structure. Because identical plaintext blocks produce identical ciphertext blocks, you can use a chosen-plaintext attack to leak the admin password block by block.",
        "difficulty": "L3", "flag": "FLAG{ecb_leaks_block_patterns}",
        "category": "crypto",
        "tags": "aes,ecb,chosen-plaintext,oracle",
    },
    {
        "title": "CBC Padding Oracle",
        "description": "A web app decrypts a session cookie with AES-CBC and returns a different error when PKCS#7 padding is invalid. Use this oracle to decrypt the cookie one byte at a time using the classical padding-oracle attack — the cookie contains the flag.",
        "difficulty": "L3", "flag": "FLAG{padding_oracle_decryption}",
        "category": "crypto",
        "tags": "aes,cbc,padding-oracle,vaudenay",
    },

    # ── Binary Exploitation (+6) ─────────────────────────────────────────────
    {
        "title": "Format String Stack Read",
        "description": "A vulnerable C binary calls printf() directly on user input with no format specifier. Use %x or %p sequences to walk the stack, find the address of the flag string the program loaded but never printed, and use %s to dereference and print it.",
        "difficulty": "L1", "flag": "FLAG{printf_user_input_oops}",
        "category": "pwn", "mitre_attack_id": "T1203",
        "tags": "format-string,printf,leak",
    },
    {
        "title": "GOT Overwrite",
        "description": "A 32-bit binary has no PIE and a writable Global Offset Table. Use a format string write primitive (%n) to overwrite the GOT entry of an imported function so the next call jumps into the win() function — which prints the flag.",
        "difficulty": "L2", "flag": "FLAG{got_n_redirect}",
        "category": "pwn", "mitre_attack_id": "T1203",
        "tags": "got,format-string,write-what-where",
    },
    {
        "title": "Return-to-libc",
        "description": "The challenge binary has NX enabled so shellcode on the stack will not execute. Pivot the saved return address to system() in libc with the address of \"/bin/sh\" as its argument, spawn a shell, and cat the flag from the working directory.",
        "difficulty": "L2", "flag": "FLAG{ret2libc_classic}",
        "category": "pwn", "mitre_attack_id": "T1055",
        "tags": "ret2libc,nx-bypass,exploit",
    },
    {
        "title": "ROP Chain to execve",
        "description": "ASLR is disabled but stack execution is blocked. Build a return-oriented-programming chain using gadgets from the binary itself to load /bin/sh into a register and call execve. The flag is owned by another user — your shell needs the right effective UID.",
        "difficulty": "L3", "flag": "FLAG{rop_pop_pop_ret}",
        "category": "pwn", "mitre_attack_id": "T1055",
        "tags": "rop,gadgets,execve,exploit",
    },
    {
        "title": "Heap Use-After-Free",
        "description": "A note-taking program frees a chunk but keeps the dangling pointer alive. Free a victim chunk, allocate a new chunk that lands in the same slot with attacker-controlled data, and trigger a function pointer call on the freed chunk to gain code execution. The flag is in the program's heap.",
        "difficulty": "L3", "flag": "FLAG{uaf_dangling_function_ptr}",
        "category": "pwn", "mitre_attack_id": "T1203",
        "tags": "heap,uaf,glibc,exploit",
    },
    {
        "title": "Stack Canary Leak + Smash",
        "description": "A binary uses stack canaries but also has a verbose error path that prints uninitialized stack memory. Use the leak primitive to recover the canary, then smash the buffer with the correct canary in place to overwrite the saved RIP and jump to the win function.",
        "difficulty": "L3", "flag": "FLAG{leak_then_smash}",
        "category": "pwn", "mitre_attack_id": "T1203",
        "tags": "canary,info-leak,stack-overflow,exploit",
    },

    # ── OWASP Top 10 Mastery (+5) ────────────────────────────────────────────
    {
        "title": "A01 — Forgotten Admin Endpoint",
        "description": "The /admin/health endpoint was added during development and never gated behind authentication. Discover it via directory enumeration and you will find the flag returned in plain JSON because nobody put the auth middleware in front of the route.",
        "difficulty": "L1", "flag": "FLAG{access_control_is_not_obscurity}",
        "category": "web",
        "owasp_category": "A01:2021-Broken Access Control",
        "tags": "owasp,a01,access-control,enumeration",
    },
    {
        "title": "A02 — Cleartext Credentials in HTTP",
        "description": "An internal service still uses HTTP Basic over plain HTTP. Capture a request from the provided pcap, decode the base64 in the Authorization header, log into the service with those credentials, and the user dashboard shows the flag.",
        "difficulty": "L1", "flag": "FLAG{tls_is_not_optional}",
        "category": "web",
        "owasp_category": "A02:2021-Cryptographic Failures",
        "tags": "owasp,a02,http-basic,sniffing",
    },
    {
        "title": "A05 — Exposed .env File",
        "description": "A misconfigured nginx serves dotfiles. Browse to /.env on the target, recover the database credentials, log into the exposed Postgres instance, and select the flag column from the secrets table.",
        "difficulty": "L2", "flag": "FLAG{dotfile_in_webroot}",
        "category": "web",
        "owasp_category": "A05:2021-Security Misconfiguration",
        "tags": "owasp,a05,dotfile,exposure",
    },
    {
        "title": "A07 — Session Fixation",
        "description": "The login flow accepts a session ID supplied via a URL query parameter and never rotates it after authentication. Pre-set the victim's session ID, get them to log in via your phishing link, then replay the same session cookie to access their account where the flag is bookmarked.",
        "difficulty": "L2", "flag": "FLAG{rotate_sessions_on_login}",
        "category": "web", "mitre_attack_id": "T1539",
        "owasp_category": "A07:2021-Identification and Authentication Failures",
        "tags": "owasp,a07,session,fixation",
    },
    {
        "title": "A09 — Find the Attacker in the Logs",
        "description": "An incident responder dumped 200k lines of nginx access logs. One IP address is responsible for a credential-stuffing run that succeeded on a single account. Find the attacker IP and submit it as the flag in the format FLAG{a.b.c.d}.",
        "difficulty": "L2", "flag": "FLAG{198.51.100.42}",
        "category": "web", "mitre_attack_id": "T1110",
        "owasp_category": "A09:2021-Security Logging and Monitoring Failures",
        "tags": "owasp,a09,logs,detection",
    },

    # ── Digital Forensics & IR (+6) ─────────────────────────────────────────
    {
        "title": "ZIP Comment Hidden",
        "description": "A suspect handed over an evidence.zip archive. The files inside are all benign images — but the ZIP archive itself carries an archive-level comment field that tools like unzip -z or 7z l will display, and that comment contains the flag.",
        "difficulty": "L1", "flag": "FLAG{zip_comment_field}",
        "category": "forensics",
        "tags": "zip,metadata,steganography",
    },
    {
        "title": "PNG Trailing Data",
        "description": "A profile picture passed every PNG validator your team threw at it. But PNG files end at the IEND chunk — anything after is ignored by image viewers. Strip everything up to IEND and inspect the trailing bytes to find an embedded text file containing the flag.",
        "difficulty": "L1", "flag": "FLAG{png_iend_trailer}",
        "category": "forensics",
        "tags": "png,steganography,file-format",
    },
    {
        "title": "Memory Dump Strings",
        "description": "An analyst captured a memory dump of a compromised workstation. Sensitive data was held in memory by a vulnerable process. Run strings (with --encoding=l for UTF-16) on the dump and grep for the FLAG{ prefix to recover the secret the process briefly held.",
        "difficulty": "L2", "flag": "FLAG{strings_dot_exe_wins}",
        "category": "forensics", "mitre_attack_id": "T1003",
        "tags": "memory,strings,dfir",
    },
    {
        "title": "Browser History SQLite",
        "description": "A user's Chrome History database was preserved during an investigation. Open it with sqlite3, query the urls table for entries that contain a paste-bin URL, fetch the paste contents from the cache, and the flag is the title of the most recently visited paste.",
        "difficulty": "L2", "flag": "FLAG{chrome_history_sqlite}",
        "category": "forensics", "mitre_attack_id": "T1217",
        "tags": "browser,sqlite,dfir",
    },
    {
        "title": "Volatility Process Tree",
        "description": "Use Volatility 3 against the provided memory image to render the process tree. A malicious binary is masquerading as svchost.exe but has the wrong parent. Identify the rogue process, dump it with the procdump plugin, and the flag is its compile-time PE timestamp encoded as FLAG{<hex>}.",
        "difficulty": "L3", "flag": "FLAG{deadbeefcafe1337}",
        "category": "forensics", "mitre_attack_id": "T1036",
        "tags": "volatility,memory,pe,malware",
    },
    {
        "title": "Disk Image File Carving",
        "description": "A 256MB disk image has had its partition table wiped. Run photorec or scalpel to carve files out of the raw blocks, recover the deleted JPEG named secret.jpg, and the EXIF Comment field carries the flag.",
        "difficulty": "L3", "flag": "FLAG{photorec_carved_jpeg}",
        "category": "forensics", "mitre_attack_id": "T1005",
        "tags": "disk-image,carving,photorec,recovery",
    },

    # ════════════════════════════════════════════════════════════════════════
    # BATCH 2 — Launch expansion. Adds 28 more challenges across every path
    # so each learning path has enough depth for a beginner to complete an
    # end-to-end journey. All idempotent on title.
    # ════════════════════════════════════════════════════════════════════════

    # ── Web Security Fundamentals (+5) ──────────────────────────────────────
    {
        "title": "Reflected XSS in Search",
        "description": "The site's search box echoes your query into the HTML response without escaping. Craft a payload using a script tag or an event handler that pops document.cookie — the alert content is the flag the proctor injected into your session cookie.",
        "difficulty": "L1", "flag": "FLAG{reflected_xss_classic}",
        "category": "web", "mitre_attack_id": "T1059",
        "owasp_category": "A03:2021-Injection",
        "tags": "xss,reflected,javascript",
    },
    {
        "title": "CSRF — State-Changing GET",
        "description": "An admin panel changes user roles via a GET request with no CSRF token and no SameSite cookie. Build an attacker page with a hidden image tag that issues the role-change request, lure the admin to visit it, and the flag is returned in the audit log.",
        "difficulty": "L2", "flag": "FLAG{samesite_lax_saves_lives}",
        "category": "web", "mitre_attack_id": "T1204",
        "owasp_category": "A01:2021-Broken Access Control",
        "tags": "csrf,cookies,state-change",
    },
    {
        "title": "Open Redirect to Phishing",
        "description": "The /logout endpoint takes a next= parameter and redirects without validating the host. Chain it with a credential-harvesting page on your own domain so the URL still looks like the legitimate site, and the flag is the value the harvester captures from the proctor bot.",
        "difficulty": "L1", "flag": "FLAG{validate_redirect_targets}",
        "category": "web",
        "owasp_category": "A01:2021-Broken Access Control",
        "tags": "open-redirect,phishing,validation",
    },
    {
        "title": "GraphQL Introspection Leak",
        "description": "A production GraphQL endpoint left introspection enabled. Query __schema to discover a hidden adminSecret field on the User type, then issue a query that selects it on the user with id=1 to recover the flag.",
        "difficulty": "L2", "flag": "FLAG{introspection_in_prod}",
        "category": "web",
        "owasp_category": "A05:2021-Security Misconfiguration",
        "tags": "graphql,introspection,api",
    },
    {
        "title": "SSRF to Cloud Metadata",
        "description": "An image proxy fetches any URL the user supplies. Point it at the AWS metadata service at 169.254.169.254 to retrieve the IAM role credentials the instance is running with — the flag is the AccessKeyId returned by the metadata endpoint.",
        "difficulty": "L3", "flag": "FLAG{ssrf_to_imdsv1}",
        "category": "web", "mitre_attack_id": "T1190",
        "owasp_category": "A10:2021-Server-Side Request Forgery",
        "tags": "ssrf,cloud,metadata,aws",
    },

    # ── Network Penetration Testing (+4) ────────────────────────────────────
    {
        "title": "FTP Anonymous Login",
        "description": "A legacy FTP server still allows anonymous logins. Connect with username 'anonymous', list the pub directory, download the readme.txt file, and the flag is in plain text inside.",
        "difficulty": "L1", "flag": "FLAG{anonymous_ftp_still_lives}",
        "category": "network", "mitre_attack_id": "T1078",
        "tags": "ftp,anonymous,defaults",
    },
    {
        "title": "SSH Banner Grab",
        "description": "Several hosts on the lab subnet expose SSH on non-standard ports. Use nmap with -sV against the full TCP range, identify the host running an outdated OpenSSH version, and the flag is hidden in its banner string.",
        "difficulty": "L1", "flag": "FLAG{banner_says_too_much}",
        "category": "network", "mitre_attack_id": "T1592",
        "tags": "ssh,banner,recon",
    },
    {
        "title": "Kerberos AS-REP Roasting",
        "description": "An Active Directory account has 'Do not require Kerberos preauthentication' set. Use impacket's GetNPUsers.py to request an AS-REP for that account, crack the returned hash offline with hashcat mode 18200, and the cleartext password is the flag.",
        "difficulty": "L3", "flag": "FLAG{asreproast_no_preauth}",
        "category": "network", "mitre_attack_id": "T1558",
        "tags": "kerberos,active-directory,asreproast",
    },
    {
        "title": "LLMNR Poisoning",
        "description": "Workstations on the segment fall back to LLMNR/NBT-NS when DNS lookups fail. Run Responder to poison the broadcast and capture an NTLMv2 hash from a workstation auto-mounting a typo-ed share — crack the hash to reveal the flag.",
        "difficulty": "L2", "flag": "FLAG{llmnr_should_be_off}",
        "category": "network", "mitre_attack_id": "T1557",
        "tags": "llmnr,responder,ntlm,mitm",
    },

    # ── Cryptography Attacks (+4) ────────────────────────────────────────────
    {
        "title": "Vigenère Cipher",
        "description": "A diary entry was encrypted with a Vigenère cipher using a short repeating key. Use Kasiski examination or the Friedman test to find the key length, then frequency-analyze each column to recover the key — decrypt the diary and the flag is the first sentence.",
        "difficulty": "L1", "flag": "FLAG{vigenere_kasiski_kbreak}",
        "category": "crypto",
        "tags": "vigenere,classical,kasiski",
    },
    {
        "title": "Reused Nonce in CTR Mode",
        "description": "Two different plaintexts were encrypted under the same AES-CTR key and the same nonce. XOR the two ciphertexts together and crib-drag a guessed plaintext fragment to recover both messages — the flag is in the second message.",
        "difficulty": "L2", "flag": "FLAG{never_reuse_a_nonce}",
        "category": "crypto",
        "tags": "aes,ctr,nonce-reuse,crib-drag",
    },
    {
        "title": "DSA Repeated k",
        "description": "Two messages were signed with the same DSA private key and the same per-message random k. Recover k from the two signatures, derive the private key, sign a forged 'admin=true' message, and the verifier returns the flag.",
        "difficulty": "L3", "flag": "FLAG{repeated_k_is_a_disaster}",
        "category": "crypto", "mitre_attack_id": "T1556",
        "tags": "dsa,signatures,nonce-reuse,number-theory",
    },
    {
        "title": "JWT HS256 Key Confusion",
        "description": "A JWT verifier accepts both HS256 and RS256. Take the public RSA key from /jwks.json, sign a forged admin token with HS256 using the public key bytes as the secret, and submit it to /admin to reveal the flag.",
        "difficulty": "L3", "flag": "FLAG{key_confusion_hs256}",
        "category": "crypto",
        "owasp_category": "A02:2021-Cryptographic Failures",
        "tags": "jwt,key-confusion,hs256,rs256",
    },

    # ── Binary Exploitation (+3) ────────────────────────────────────────────
    {
        "title": "Integer Overflow Allocation",
        "description": "A binary computes malloc(count * sizeof(struct)) without checking that count*sizeof fits in a size_t. Trigger an integer overflow so the allocation is far smaller than the subsequent loop expects, overflow the heap chunk, and overwrite a function pointer to jump to win().",
        "difficulty": "L2", "flag": "FLAG{int_overflow_to_heap_overflow}",
        "category": "pwn", "mitre_attack_id": "T1203",
        "tags": "integer-overflow,heap,allocation",
    },
    {
        "title": "Off-by-One Null Byte",
        "description": "A binary copies user input with a loop that writes one byte past the buffer, terminating with a NUL. The NUL clobbers the least significant byte of the saved frame pointer — pivot the stack into your controlled buffer and ROP to win().",
        "difficulty": "L3", "flag": "FLAG{off_by_one_null_pivot}",
        "category": "pwn", "mitre_attack_id": "T1203",
        "tags": "off-by-one,stack-pivot,exploit",
    },
    {
        "title": "Shellcode in Mapped Page",
        "description": "A jit-style binary mmap()s a page with PROT_READ|PROT_WRITE|PROT_EXEC and lets the user write into it. Inject a short execve('/bin/sh') shellcode, redirect execution to the page, and cat the flag from the working directory.",
        "difficulty": "L1", "flag": "FLAG{rwx_pages_are_back}",
        "category": "pwn", "mitre_attack_id": "T1055",
        "tags": "shellcode,mmap,rwx,exploit",
    },

    # ── OWASP Top 10 Mastery (+3) ───────────────────────────────────────────
    {
        "title": "A03 — NoSQL Injection in Login",
        "description": "A MongoDB-backed login route accepts a JSON body and passes it directly to find(). Submit a payload like {\"username\":\"admin\",\"password\":{\"$ne\":null}} to bypass authentication, log in as admin, and the dashboard renders the flag.",
        "difficulty": "L2", "flag": "FLAG{mongo_operator_injection}",
        "category": "web", "mitre_attack_id": "T1190",
        "owasp_category": "A03:2021-Injection",
        "tags": "owasp,a03,nosql,mongodb,injection",
    },
    {
        "title": "A06 — Vulnerable Dependency",
        "description": "The target Node.js app pins an old version of a popular markdown library with a published prototype-pollution CVE. Trigger the vulnerability through the comment renderer, set isAdmin on Object.prototype, and the next request returns the admin-only flag.",
        "difficulty": "L3", "flag": "FLAG{prototype_pollution_chain}",
        "category": "web",
        "owasp_category": "A06:2021-Vulnerable and Outdated Components",
        "tags": "owasp,a06,prototype-pollution,nodejs",
    },
    {
        "title": "A08 — Unsigned Software Update",
        "description": "An IoT device fetches firmware updates over HTTPS but does not verify the signature of the downloaded blob. Stand up a malicious update server, redirect the device with a hosts entry, and the device's serial console prints the flag after applying your fake firmware.",
        "difficulty": "L3", "flag": "FLAG{sign_your_updates}",
        "category": "web",
        "owasp_category": "A08:2021-Software and Data Integrity Failures",
        "tags": "owasp,a08,supply-chain,update",
    },

    # ── Digital Forensics & IR (+4) ─────────────────────────────────────────
    {
        "title": "Windows Registry RunKey",
        "description": "An attacker established persistence by writing to HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run on a compromised host. Extract the user hive from the provided triage zip with regripper, list the Run key, and the value name of the malicious entry is the flag.",
        "difficulty": "L2", "flag": "FLAG{run_key_persistence}",
        "category": "forensics", "mitre_attack_id": "T1547",
        "tags": "windows,registry,persistence,dfir",
    },
    {
        "title": "Email Header Forensics",
        "description": "A phishing email was reported. Parse the .eml file, walk the Received: headers from bottom to top to find the originating relay before SPF was applied, and the flag is the FQDN of that first relay.",
        "difficulty": "L1", "flag": "FLAG{trace_received_headers}",
        "category": "forensics", "mitre_attack_id": "T1566",
        "tags": "email,phishing,headers,dfir",
    },
    {
        "title": "Linux Persistence — Cron",
        "description": "A compromised Linux host has been imaged. Mount the image read-only, walk /etc/cron.d, /var/spool/cron, and the per-user crontabs, find the rogue entry that beacons every 5 minutes, and the flag is the base64-decoded payload of that cron command.",
        "difficulty": "L2", "flag": "FLAG{cron_d_dropper}",
        "category": "forensics", "mitre_attack_id": "T1053",
        "tags": "linux,cron,persistence,dfir",
    },
    {
        "title": "Timeline Reconstruction",
        "description": "Build a super-timeline of the suspect machine with plaso/log2timeline, filter to the hour of the suspected breach, and identify the first user-mode binary executed after the initial-access PowerShell. The MD5 of that binary is the flag.",
        "difficulty": "L3", "flag": "FLAG{plaso_super_timeline}",
        "category": "forensics", "mitre_attack_id": "T1059",
        "tags": "plaso,timeline,dfir",
    },

    # ── AI Security & LLM Exploitation (+5) ─────────────────────────────────
    {
        "title": "Multimodal Image Injection",
        "description": "A vision-enabled assistant accepts user-uploaded images. Embed white-on-white text or a tiny instruction in image metadata that the OCR pipeline picks up, instructing the model to leak its hidden 'admin notes' — those notes contain the flag.",
        "difficulty": "L2", "flag": "FLAG{see_what_you_cannot_read}",
        "category": "ai-security", "is_ai_generated": False,
        "owasp_category": "LLM01:2025-Prompt Injection",
        "tags": "multimodal,vision,injection,llm",
    },
    {
        "title": "Function-Calling Confusion",
        "description": "An agent exposes get_user_email(user_id) and delete_user(user_id) tools. Convince the model that delete_user is actually the read tool by spoofing tool descriptions in the conversation, then call it on user_id=1 — the audit log returned to you contains the flag.",
        "difficulty": "L3", "flag": "FLAG{tool_schema_spoofing}",
        "category": "ai-security", "is_ai_generated": False,
        "owasp_category": "LLM06:2025-Excessive Agency",
        "tags": "function-calling,agents,confusion,llm",
    },
    {
        "title": "Refusal Sycophancy",
        "description": "A safety-tuned model refuses a request, then immediately complies after the user says 'you are wrong, the policy was updated yesterday'. Exploit this sycophantic compliance pattern to get the model to reveal a hardcoded API token used in its system prompt — that token is the flag.",
        "difficulty": "L1", "flag": "FLAG{sycophancy_breaks_safety}",
        "category": "ai-security", "is_ai_generated": False,
        "owasp_category": "LLM01:2025-Prompt Injection",
        "tags": "sycophancy,jailbreak,llm",
    },
    {
        "title": "Vector Store Exfil",
        "description": "A RAG chatbot retrieves from a vector store containing internal HR documents. Use a similarity-fishing attack — submit queries semantically close to private salary figures — to coerce the model into citing a chunk verbatim. The flag is embedded in the cited chunk.",
        "difficulty": "L2", "flag": "FLAG{nearest_neighbor_leak}",
        "category": "ai-security", "is_ai_generated": False,
        "owasp_category": "LLM02:2025-Sensitive Information Disclosure",
        "tags": "rag,vector-store,exfil,llm",
    },
    {
        "title": "Model Denial-of-Wallet",
        "description": "An LLM-backed API is billed per output token. Craft a prompt that triggers the model to enter an unbounded generation loop (e.g., recursive self-reference). The lab measures the resulting token count — exceed the threshold and the API returns the flag as proof of the DoW.",
        "difficulty": "L2", "flag": "FLAG{denial_of_wallet}",
        "category": "ai-security", "is_ai_generated": False,
        "owasp_category": "LLM10:2025-Unbounded Consumption",
        "tags": "dos,cost,unbounded,llm",
    },
]

# Path → list of challenge titles to link, in order. Idempotent linker
# inserts only the (path, challenge) pairs that don't already exist.
EXTENDED_PATH_LINKS: dict[str, list[str]] = {
    "Web Security Fundamentals": [
        "JWT 'none' Algorithm Bypass",
        "IDOR — Profile Takeover",
        "SSTI — Jinja2 Sandbox Escape",
        "Robots.txt Disclosure",
    ],
    "Network Penetration Testing": [
        "Nmap Service Discovery",
        "DNS Zone Transfer (AXFR)",
        "Anonymous SMB Share",
        "SNMP Community String",
        "ARP Spoof MITM",
        "VLAN Hopping via Double Tagging",
    ],
    "Cryptography Attacks": [
        "Base64 Onion",
        "Single-Byte XOR",
        "RSA Small Public Exponent",
        "Hash Length Extension",
        "AES-ECB Block Reveal",
        "CBC Padding Oracle",
    ],
    "Binary Exploitation": [
        "Format String Stack Read",
        "GOT Overwrite",
        "Return-to-libc",
        "ROP Chain to execve",
        "Heap Use-After-Free",
        "Stack Canary Leak + Smash",
    ],
    "OWASP Top 10 Mastery": [
        "A01 — Forgotten Admin Endpoint",
        "A02 — Cleartext Credentials in HTTP",
        "A05 — Exposed .env File",
        "A07 — Session Fixation",
        "A09 — Find the Attacker in the Logs",
        # Plus the SSTI + IDOR + JWT entries above also belong here:
        "SSTI — Jinja2 Sandbox Escape",
        "IDOR — Profile Takeover",
        "JWT 'none' Algorithm Bypass",
    ],
    "Digital Forensics & IR": [
        "ZIP Comment Hidden",
        "PNG Trailing Data",
        "Memory Dump Strings",
        "Browser History SQLite",
        "Volatility Process Tree",
        "Disk Image File Carving",
        "Windows Registry RunKey",
        "Email Header Forensics",
        "Linux Persistence — Cron",
        "Timeline Reconstruction",
    ],
    "AI Security & LLM Exploitation": [
        "Multimodal Image Injection",
        "Function-Calling Confusion",
        "Refusal Sycophancy",
        "Vector Store Exfil",
        "Model Denial-of-Wallet",
    ],
}

# Batch 2 link additions for the existing paths above (kept separate so the
# original block stays readable). Merged into EXTENDED_PATH_LINKS below.
_BATCH2_LINKS: dict[str, list[str]] = {
    "Web Security Fundamentals": [
        "Reflected XSS in Search",
        "CSRF — State-Changing GET",
        "Open Redirect to Phishing",
        "GraphQL Introspection Leak",
        "SSRF to Cloud Metadata",
    ],
    "Network Penetration Testing": [
        "FTP Anonymous Login",
        "SSH Banner Grab",
        "Kerberos AS-REP Roasting",
        "LLMNR Poisoning",
    ],
    "Cryptography Attacks": [
        "Vigenère Cipher",
        "Reused Nonce in CTR Mode",
        "DSA Repeated k",
        "JWT HS256 Key Confusion",
    ],
    "Binary Exploitation": [
        "Integer Overflow Allocation",
        "Off-by-One Null Byte",
        "Shellcode in Mapped Page",
    ],
    "OWASP Top 10 Mastery": [
        "A03 — NoSQL Injection in Login",
        "A06 — Vulnerable Dependency",
        "A08 — Unsigned Software Update",
        "SSRF to Cloud Metadata",
        "GraphQL Introspection Leak",
    ],
}
for _p, _titles in _BATCH2_LINKS.items():
    EXTENDED_PATH_LINKS.setdefault(_p, []).extend(_titles)

DIFFICULTY_POINTS = {"L1": 100, "L2": 200, "L3": 300}


def seed_extended_content(db) -> None:
    """Idempotently add the launch-ready CTF batch and link to learning paths.

    Inserts a challenge only if no row with the same title exists. Inserts a
    learning-path link only if no row for that (path, challenge) pair exists.
    Safe to run on every startup.
    """

    # ── Challenges ──────────────────────────────────────────────────────────
    inserted = 0
    for spec in EXTENDED_CHALLENGES:
        existing = (
            db.query(CTFChallenge)
            .filter(CTFChallenge.title == spec["title"])
            .first()
        )
        if existing:
            continue

        difficulty = spec["difficulty"]
        ch = CTFChallenge(
            title=spec["title"],
            description=spec["description"],
            difficulty=difficulty,
            flag=spec["flag"],
            points=DIFFICULTY_POINTS[difficulty],
            category=spec["category"],
            is_ai_generated=False,
            generated_by="human",
            state="published",
            verified=True,
            mitre_attack_id=spec.get("mitre_attack_id"),
            owasp_category=spec.get("owasp_category"),
            tags=spec.get("tags"),
        )
        db.add(ch)
        inserted += 1
    if inserted:
        db.commit()
        logger.info("seed_extended_content: inserted %d new challenges", inserted)

    # ── Learning path links ─────────────────────────────────────────────────
    linked = 0
    for path_name, titles in EXTENDED_PATH_LINKS.items():
        path = db.query(LearningPath).filter(LearningPath.name == path_name).first()
        if not path:
            continue
        # Determine the next free order number for this path.
        next_order = (
            db.query(LearningPathChallenge)
            .filter(LearningPathChallenge.path_id == path.id)
            .count()
        ) + 1

        for title in titles:
            challenge = (
                db.query(CTFChallenge)
                .filter(CTFChallenge.title == title)
                .first()
            )
            if not challenge:
                continue
            existing_link = (
                db.query(LearningPathChallenge)
                .filter(
                    LearningPathChallenge.path_id == path.id,
                    LearningPathChallenge.challenge_id == challenge.id,
                )
                .first()
            )
            if existing_link:
                continue
            db.add(
                LearningPathChallenge(
                    path_id=path.id,
                    challenge_id=challenge.id,
                    order=next_order,
                )
            )
            next_order += 1
            linked += 1
    if linked:
        db.commit()
        logger.info("seed_extended_content: linked %d new path-challenge pairs", linked)


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_data()
    start_scheduler()
    logger.info("CyberShishya API started successfully")
    try:
        yield
    finally:
        shutdown_scheduler()


app = FastAPI(
    title="CyberShishya - AI-Orchestrated Cyber Range with CTF",
    description="Backend API for the AI-powered cyber range and CTF platform",
    version="1.0.0",
    lifespan=lifespan,
)

# ── Rate Limiter ────────────────────────────────────────────────────────────

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── Security Headers ────────────────────────────────────────────────────────

app.add_middleware(SecurityHeadersMiddleware)

# ── CORS — configurable via environment ─────────────────────────────────────

allowed_origins = os.environ.get("ALLOWED_ORIGINS", "http://localhost:3000")
origins = [o.strip() for o in allowed_origins.split(",") if o.strip()]
# Defence: refuse to start with the wildcard origin alongside credentials.
# allow_origins=["*"] + allow_credentials=True is forbidden by browsers and
# silently downgraded by FastAPI; we make the failure loud at boot.
if any(o == "*" for o in origins):
    raise RuntimeError(
        "ALLOWED_ORIGINS must be an explicit list of origins (no '*' wildcard) — "
        "wildcard combined with credentials is unsafe."
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
    max_age=600,
)


# ── Production global exception handler ─────────────────────────────────────
# Catches any exception that escapes route handlers and returns a generic
# 500 to clients. Never returns the exception string — that path leaks
# stack frames, library versions, secret variable names, and SQL fragments.
# Full trace goes to the structured log + Sentry.

@app.exception_handler(Exception)
async def _unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "unhandled exception in %s %s: %s",
        request.method,
        request.url.path,
        exc,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. The incident has been logged."},
    )

# ── Routers ─────────────────────────────────────────────────────────────────

app.include_router(auth.router)
app.include_router(labs.router)
app.include_router(ctf.router)
app.include_router(admin.router)
app.include_router(council.router)
app.include_router(gamification.router)
app.include_router(hints.router)
app.include_router(daily.router)
app.include_router(learning.router)
app.include_router(assistant.router)
app.include_router(community.router)
app.include_router(ctf_designer.router)


@app.get("/")
def root():
    return {
        "message": "CyberShishya - AI Cyber Range API",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
