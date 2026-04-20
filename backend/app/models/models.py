from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, Index
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    xp = Column(Integer, default=0)
    rank = Column(String(30), default="Script Kiddie")
    streak_days = Column(Integer, default=0)
    last_active = Column(DateTime, nullable=True)

    labs = relationship("Lab", back_populates="user")
    submissions = relationship("CTFSubmission", back_populates="user")
    badges = relationship("UserBadge", back_populates="user")
    hint_requests = relationship("HintRequest", back_populates="user")
    skill_scores = relationship("UserSkill", back_populates="user")


class Lab(Base):
    __tablename__ = "labs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    container_id = Column(String(100), nullable=True)
    lab_type = Column(String(50), nullable=False, default="vuln-lab")
    status = Column(String(20), nullable=False, default="running")
    port = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    # Online-hosting additions: per-spawn subdomain + minted HMAC flag
    subdomain = Column(String(100), nullable=True, unique=True, index=True)
    expected_flag = Column(String(128), nullable=True, index=True)

    user = relationship("User", back_populates="labs")


class CTFChallenge(Base):
    __tablename__ = "ctf_challenges"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    difficulty = Column(String(10), nullable=False)  # L1, L2, L3
    flag = Column(String(255), nullable=False)
    points = Column(Integer, nullable=False)
    category = Column(String(50), nullable=False)
    is_ai_generated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    mitre_attack_id = Column(String(20), nullable=True)
    owasp_category = Column(String(50), nullable=True)
    nice_category = Column(String(50), nullable=True)
    tags = Column(Text, nullable=True)
    designed_by = Column(String(50), nullable=True)
    approved_by = Column(String(50), nullable=True)

    # Wave 0 — content engine + quality gating
    state = Column(String(20), nullable=False, default="published", index=True)  # published | draft | rejected | quarantined
    generated_by = Column(String(20), nullable=False, default="human")  # human | council
    verified = Column(Boolean, default=False)
    verification_log = Column(Text, nullable=True)
    quality_score = Column(Integer, nullable=True)  # 1-10 from Evaluator
    rejection_count = Column(Integer, default=0)  # incremented on user bug reports

    # CTF Designer — security level system
    security_level = Column(Integer, nullable=True)  # 1-5 (SL1 Unprotected → SL5 Red Team), null for legacy
    defenses = Column(Text, nullable=True)  # JSON list of defense descriptions
    requested_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    submissions = relationship("CTFSubmission", back_populates="challenge")
    hints = relationship("ChallengeHint", back_populates="challenge")
    requested_by = relationship("User", foreign_keys=[requested_by_user_id])


class CTFSubmission(Base):
    __tablename__ = "ctf_submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    challenge_id = Column(Integer, ForeignKey("ctf_challenges.id"), nullable=False)
    submitted_flag = Column(String(255), nullable=False)
    is_correct = Column(Boolean, default=False)
    submitted_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="submissions")
    challenge = relationship("CTFChallenge", back_populates="submissions")


class LearningPath(Base):
    __tablename__ = "learning_paths"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    difficulty = Column(String(20), nullable=False)  # beginner, intermediate, advanced
    category = Column(String(50), nullable=False)
    estimated_hours = Column(Integer, nullable=True)
    icon = Column(String(100), nullable=True)
    order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    challenges = relationship("LearningPathChallenge", back_populates="path")


class LearningPathChallenge(Base):
    __tablename__ = "learning_path_challenges"

    id = Column(Integer, primary_key=True, index=True)
    path_id = Column(Integer, ForeignKey("learning_paths.id"), nullable=False)
    challenge_id = Column(Integer, ForeignKey("ctf_challenges.id"), nullable=False)
    order = Column(Integer, nullable=False)

    path = relationship("LearningPath", back_populates="challenges")
    challenge = relationship("CTFChallenge")

    __table_args__ = (
        Index("ix_lpc_challenge", "challenge_id"),
        Index("ix_lpc_path_order", "path_id", "order"),
    )


class UserPathProgress(Base):
    __tablename__ = "user_path_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    path_id = Column(Integer, ForeignKey("learning_paths.id"), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    current_challenge_order = Column(Integer, default=1)

    user = relationship("User")
    path = relationship("LearningPath")

    __table_args__ = (
        Index("ix_upp_user_path", "user_id", "path_id", unique=True),
        Index("ix_upp_user_completed", "user_id", "completed_at"),
    )


class UserBadge(Base):
    __tablename__ = "user_badges"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    badge_name = Column(String(100), nullable=False)
    badge_icon = Column(String(100), nullable=True)
    badge_description = Column(String(255), nullable=True)
    earned_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="badges")


class UserSkill(Base):
    __tablename__ = "user_skills"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category = Column(String(50), nullable=False)  # web, pwn, crypto, etc.
    score = Column(Integer, default=0)
    challenges_solved = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="skill_scores")


class ChallengeHint(Base):
    __tablename__ = "challenge_hints"

    id = Column(Integer, primary_key=True, index=True)
    challenge_id = Column(Integer, ForeignKey("ctf_challenges.id"), nullable=False)
    hint_level = Column(Integer, nullable=False)  # 1, 2, 3 for progressive hints
    hint_text = Column(Text, nullable=False)
    points_cost = Column(Integer, nullable=False)
    is_ai_generated = Column(Boolean, default=True)

    challenge = relationship("CTFChallenge", back_populates="hints")


class HintRequest(Base):
    __tablename__ = "hint_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    challenge_id = Column(Integer, ForeignKey("ctf_challenges.id"), nullable=False)
    hint_level = Column(Integer, nullable=False)
    ai_response = Column(Text, nullable=True)
    requested_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="hint_requests")
    challenge = relationship("CTFChallenge")


class DailyChallenge(Base):
    __tablename__ = "daily_challenges"

    id = Column(Integer, primary_key=True, index=True)
    challenge_id = Column(Integer, ForeignKey("ctf_challenges.id"), nullable=False)
    date = Column(String(10), nullable=False)  # "2024-01-15"
    cve_id = Column(String(20), nullable=True)  # e.g. "CVE-2024-1234"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    challenge = relationship("CTFChallenge")


# ── AI Assistant Conversations ────────────────────────────────────────────────


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False, default="New Chat")
    mode = Column(String(20), nullable=False, default="single")  # single, council, debate, mentor
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User")
    messages = relationship("ConversationMessage", back_populates="conversation", order_by="ConversationMessage.created_at")


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant, council
    content = Column(Text, nullable=False)
    provider = Column(String(30), nullable=True)  # openai, claude, gemini, groq, mistral
    provider_name = Column(String(50), nullable=True)  # Arjun, Vidya, etc.
    mode = Column(String(20), nullable=True)  # single, council, debate, mentor
    metadata_json = Column(Text, nullable=True)  # JSON: latency, council_responses, etc.
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")


# ── Wave 0: Community, solve feed, audit, reports ────────────────────────────


class Writeup(Base):
    __tablename__ = "writeups"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    challenge_id = Column(Integer, ForeignKey("ctf_challenges.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    content_md = Column(Text, nullable=False)
    votes = Column(Integer, default=0)
    is_ai_draft = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User")
    challenge = relationship("CTFChallenge")


class WriteupVote(Base):
    __tablename__ = "writeup_votes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    writeup_id = Column(Integer, ForeignKey("writeups.id"), nullable=False, index=True)
    value = Column(Integer, nullable=False)  # +1 or -1
    created_at = Column(DateTime, default=datetime.utcnow)


class SolveEvent(Base):
    __tablename__ = "solve_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    challenge_id = Column(Integer, ForeignKey("ctf_challenges.id"), nullable=False, index=True)
    first_blood = Column(Boolean, default=False)
    points_awarded = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User")
    challenge = relationship("CTFChallenge")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(60), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    username = Column(String(50), nullable=True)
    detail = Column(Text, nullable=True)
    ip = Column(String(45), nullable=True)
    user_agent = Column(String(255), nullable=True)
    success = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class ChallengeReport(Base):
    __tablename__ = "challenge_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    challenge_id = Column(Integer, ForeignKey("ctf_challenges.id"), nullable=False, index=True)
    reason = Column(String(60), nullable=False)  # broken_flag | unsolvable | offensive | other
    detail = Column(Text, nullable=True)
    resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    challenge = relationship("CTFChallenge")


# ── CTF Designer — on-demand challenge generation ──────────────────────────


class CTFDesignRequest(Base):
    """Tracks learner requests for AI-designed CTF challenges."""
    __tablename__ = "ctf_design_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    category = Column(String(50), nullable=False)
    security_level = Column(Integer, nullable=False)  # 1-5
    difficulty = Column(String(10), nullable=True)  # L1/L2/L3, auto-derived if omitted
    topic = Column(String(200), nullable=True)
    learning_path_id = Column(Integer, ForeignKey("learning_paths.id"), nullable=True)
    status = Column(String(20), nullable=False, default="pending")  # pending | generating | completed | failed | rejected
    challenge_id = Column(Integer, ForeignKey("ctf_challenges.id"), nullable=True)
    error_detail = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User")
    challenge = relationship("CTFChallenge")
    learning_path = relationship("LearningPath")
