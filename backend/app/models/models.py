from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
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

    submissions = relationship("CTFSubmission", back_populates="challenge")
    hints = relationship("ChallengeHint", back_populates="challenge")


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
