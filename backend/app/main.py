from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine, SessionLocal
from app.models.models import User, Lab, CTFChallenge, CTFSubmission
from app.routes import auth, labs, ctf, admin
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
                ),
                CTFChallenge(
                    title="File Upload Bypass",
                    description="The application has a file upload feature with security checks. Bypass the filters to upload a malicious file and capture the flag.",
                    difficulty="L2",
                    flag="FLAG{upload_ninja_2024}",
                    points=200,
                    category="web",
                    is_ai_generated=False,
                ),
                CTFChallenge(
                    title="Hidden Admin Panel",
                    description="There is a hidden admin panel somewhere on the target website. Use your recon skills to find it and retrieve the flag.",
                    difficulty="L1",
                    flag="FLAG{secret_panel_found}",
                    points=100,
                    category="recon",
                    is_ai_generated=False,
                ),
                CTFChallenge(
                    title="Buffer Overflow Basics",
                    description="A vulnerable C program is running on the server. Exploit the buffer overflow to overwrite the return address and capture the flag.",
                    difficulty="L3",
                    flag="FLAG{stack_smasher_2024}",
                    points=300,
                    category="pwn",
                    is_ai_generated=False,
                ),
                CTFChallenge(
                    title="XSS Cookie Stealer",
                    description="The target application is vulnerable to Cross-Site Scripting. Craft a payload that steals the admin cookie and reveals the flag.",
                    difficulty="L2",
                    flag="FLAG{cookie_monster_2024}",
                    points=200,
                    category="web",
                    is_ai_generated=False,
                ),
            ]
            db.add_all(challenges)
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
