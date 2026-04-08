from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine, SessionLocal
from app.models.models import (
    User, Lab, CTFChallenge, CTFSubmission,
    LearningPath, LearningPathChallenge, UserPathProgress,
    UserBadge, UserSkill, ChallengeHint, HintRequest, DailyChallenge,
)
from app.routes import auth, labs, ctf, admin, council, gamification, hints, daily, learning
from app.routes.auth import hash_password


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

            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_data()
    yield


app = FastAPI(
    title="CyberShishya - AI-Orchestrated Cyber Range with CTF",
    description="Backend API for the AI-powered cyber range and CTF platform",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS - allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(labs.router)
app.include_router(ctf.router)
app.include_router(admin.router)
app.include_router(council.router)
app.include_router(gamification.router)
app.include_router(hints.router)
app.include_router(daily.router)
app.include_router(learning.router)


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
