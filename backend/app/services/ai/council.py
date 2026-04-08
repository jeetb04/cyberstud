import json
import logging

from app.services.ai.openai_provider import OpenAIProvider
from app.services.ai.gemini_provider import GeminiProvider
from app.services.ai.groq_provider import GroqProvider
from app.services.ai.mistral_provider import MistralProvider
from app.services.governance import GovernanceLayer

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Difficulty / points mapping
# ---------------------------------------------------------------------------
DIFFICULTY_POINTS = {"L1": 100, "L2": 200, "L3": 300}

# ---------------------------------------------------------------------------
# AI COUNCIL ROLE ASSIGNMENTS
# ---------------------------------------------------------------------------
#
#   ┌──────────────────────────────────────────────────────────────┐
#   │                      AI COUNCIL                              │
#   │                                                              │
#   │  ROLE 1: CTF CHALLENGE DESIGNER                             │
#   │  └── OpenAI GPT-4o (best structured reasoning)              │
#   │                                                              │
#   │  ROLE 2: LAB ENVIRONMENT ARCHITECT                          │
#   │  └── Google Gemini 2.0 Flash (creative, fast, free)         │
#   │                                                              │
#   │  ROLE 3: QUALITY EVALUATOR                                  │
#   │  └── Groq / Llama 3.3 70B (ultra-fast QA reviews)          │
#   │                                                              │
#   │  ROLE 4: BOSS — SECURITY GOVERNOR (Final Authority)         │
#   │  └── Mistral AI (approves/rejects with reasoning)           │
#   │                                                              │
#   │  FALLBACK: Rule-based GovernanceLayer (if AI unavailable)   │
#   └──────────────────────────────────────────────────────────────┘
#
# Pipeline:
#   Creator (GPT/Gemini) → Evaluator (Groq) → Boss Governor (Mistral)
# ---------------------------------------------------------------------------


class CTFDesignerAI:
    """ROLE 1: CTF Challenge Designer — powered by OpenAI GPT-4o.

    GPT-4o excels at structured output and detailed scenario writing,
    making it ideal for designing realistic CTF challenges.
    """

    def __init__(self):
        self.provider = OpenAIProvider()

    def design(self, topic: str | None = None) -> dict:
        challenge = self.provider.generate_challenge(
            f"Design a CTF challenge about: {topic}"
            if topic
            else "Design a creative and educational CTF challenge."
        )

        # Ensure consistent structure
        challenge.setdefault("title", "Untitled Challenge")
        challenge.setdefault("description", "A cybersecurity challenge.")
        challenge.setdefault("difficulty", "L1")
        challenge.setdefault("flag", "FLAG{default_flag}")
        challenge.setdefault("points", 100)
        challenge.setdefault("category", "misc")

        challenge["designed_by"] = "OpenAI GPT-4o"
        return challenge


class LabArchitectAI:
    """ROLE 2: Lab Environment Architect — powered by Google Gemini.

    Gemini is creative and fast with a generous free tier,
    ideal for designing complex Docker-based lab environments.
    """

    def __init__(self):
        self.provider = GeminiProvider()

    def design(self, topic: str | None = None) -> dict:
        lab = self.provider.generate_lab_config(
            f"Generate a cybersecurity lab environment about: {topic}"
            if topic
            else "Generate a creative cybersecurity lab environment for training."
        )

        # Ensure consistent structure
        lab.setdefault("name", "Untitled Lab")
        lab.setdefault("description", "A cybersecurity training lab.")
        lab.setdefault("vulnerabilities", [])
        lab.setdefault("docker_config", {"services": {}, "networks": {}})

        lab["designed_by"] = "Google Gemini 2.0 Flash"
        return lab


class EvaluatorAI:
    """ROLE 3: Quality Evaluator — powered by Groq (Llama 3.3 70B).

    Groq delivers ultra-fast inference, perfect for quick QA reviews.
    Uses AI to evaluate content quality when available, falls back to
    rule-based validation when the API is unavailable.
    """

    def __init__(self):
        self.provider = GroqProvider()

    def evaluate_challenge(self, challenge: dict) -> dict:
        """Evaluate a CTF challenge using AI review + rule-based fixes."""

        # --- AI-powered review (if Groq is available) ---
        ai_feedback = self._ai_review_challenge(challenge)

        # --- Rule-based corrections (always applied) ---
        notes: list[str] = []
        if ai_feedback:
            notes.append(f"AI Review: {ai_feedback}")

        # Difficulty validation
        if challenge.get("difficulty") not in DIFFICULTY_POINTS:
            old = challenge.get("difficulty")
            challenge["difficulty"] = "L1"
            notes.append(f"Fixed invalid difficulty '{old}' → 'L1'.")

        # Points must match difficulty
        expected_points = DIFFICULTY_POINTS[challenge["difficulty"]]
        if challenge.get("points") != expected_points:
            old_pts = challenge.get("points")
            challenge["points"] = expected_points
            notes.append(f"Fixed points {old_pts} → {expected_points} for {challenge['difficulty']}.")

        # Flag format
        flag = challenge.get("flag", "")
        if not flag.startswith("FLAG{") or not flag.endswith("}"):
            challenge["flag"] = f"FLAG{{{flag.strip('FLAG{').strip('}')} }}"
            notes.append("Fixed flag format to FLAG{...}.")

        # Category validation
        valid_categories = ["web", "pwn", "crypto", "forensics", "misc", "network", "recon"]
        if challenge.get("category") not in valid_categories:
            old_cat = challenge.get("category")
            challenge["category"] = "misc"
            notes.append(f"Fixed invalid category '{old_cat}' → 'misc'.")

        # Description quality
        if len(challenge.get("description", "")) < 50:
            notes.append("Warning: description is very short.")

        challenge["evaluation_notes"] = notes if notes else ["No adjustments needed."]
        challenge["evaluated_by"] = "Groq Llama 3.3 70B"
        return challenge

    def evaluate_lab(self, lab_config: dict) -> dict:
        """Evaluate a lab configuration using AI review + rule-based fixes."""

        # --- AI-powered review ---
        ai_feedback = self._ai_review_lab(lab_config)

        notes: list[str] = []
        if ai_feedback:
            notes.append(f"AI Review: {ai_feedback}")

        if not lab_config.get("name"):
            lab_config["name"] = "Unnamed Lab"
            notes.append("Added missing lab name.")

        if not lab_config.get("description"):
            lab_config["description"] = "A cybersecurity training lab."
            notes.append("Added missing description.")

        if not lab_config.get("vulnerabilities"):
            lab_config["vulnerabilities"] = ["General security misconfiguration"]
            notes.append("Added default vulnerability list.")

        # Docker config checks
        docker_cfg = lab_config.get("docker_config", {})
        services = docker_cfg.get("services", {})
        if not services:
            notes.append("Warning: no services defined in docker_config.")
        else:
            for svc_name, svc_cfg in services.items():
                if "image" not in svc_cfg:
                    notes.append(f"Warning: service '{svc_name}' missing image.")
                if "networks" not in svc_cfg:
                    notes.append(f"Warning: service '{svc_name}' has no network.")

        networks = docker_cfg.get("networks", {})
        if not networks:
            notes.append("Warning: no networks defined.")

        for net_name, net_cfg in networks.items():
            if isinstance(net_cfg, dict) and not net_cfg.get("internal", False):
                notes.append(f"Note: network '{net_name}' is not internal — consider isolating.")

        lab_config["evaluation_notes"] = notes if notes else ["Lab looks good."]
        lab_config["evaluated_by"] = "Groq Llama 3.3 70B"
        return lab_config

    # ------------------------------------------------------------------ #
    # AI review helpers
    # ------------------------------------------------------------------ #

    def _ai_review_challenge(self, challenge: dict) -> str | None:
        """Use Groq to get a quick AI review of the challenge quality."""
        if not self.provider.is_available:
            return None

        system_prompt = (
            "You are a senior CTF challenge reviewer. Review this challenge for quality, "
            "realism, educational value, and difficulty accuracy. Respond with a JSON object: "
            '{"feedback": "your review in 2-3 sentences", "quality_score": 1-10}'
        )
        user_prompt = json.dumps(challenge, indent=2)

        try:
            result = self.provider._call_api(system_prompt, user_prompt)
            return result.get("feedback", "No feedback.")
        except Exception as e:
            logger.warning("Groq evaluation failed: %s", e)
            return None

    def _ai_review_lab(self, lab_config: dict) -> str | None:
        """Use Groq to get a quick AI review of the lab configuration."""
        if not self.provider.is_available:
            return None

        system_prompt = (
            "You are a senior cybersecurity lab architect reviewer. Review this lab config "
            "for safety, completeness, isolation, and educational value. Respond with a JSON object: "
            '{"feedback": "your review in 2-3 sentences", "quality_score": 1-10}'
        )
        user_prompt = json.dumps(lab_config, indent=2)

        try:
            result = self.provider._call_api(system_prompt, user_prompt)
            return result.get("feedback", "No feedback.")
        except Exception as e:
            logger.warning("Groq lab evaluation failed: %s", e)
            return None


class BossGovernorAI:
    """ROLE 4: BOSS — Security Governor — powered by Mistral AI.

    The final authority in the AI Council. Mistral reviews all content
    for security compliance, safety, and appropriateness before approval.
    Uses AI reasoning when available, falls back to rule-based governance.

    The Boss has the FINAL SAY — if it rejects, the content is rejected.
    """

    def __init__(self):
        self.provider = MistralProvider()
        self.rule_based = GovernanceLayer()  # Fallback

    def approve_challenge(self, challenge: dict) -> tuple[bool, str]:
        """Boss reviews and approves/rejects a CTF challenge.

        First applies rule-based checks (always), then AI review (if available).
        Both must pass for approval.
        """
        # Step 1: Rule-based checks (non-negotiable)
        rule_approved, rule_reason = self.rule_based.approve_challenge(challenge)
        if not rule_approved:
            return False, f"[RULES] {rule_reason}"

        # Step 2: AI-powered governance review
        ai_decision = self._ai_govern_challenge(challenge)
        if ai_decision is not None:
            if not ai_decision["approved"]:
                return False, f"[BOSS] {ai_decision['reason']}"
            return True, f"[BOSS APPROVED] {ai_decision['reason']}"

        # Fallback: rules passed, AI unavailable
        return True, "[RULES] approved (Boss AI unavailable — rule-based approval)"

    def approve_lab(self, lab_config: dict) -> tuple[bool, str]:
        """Boss reviews and approves/rejects a lab configuration.

        Same dual-layer approach: rules first, then AI review.
        """
        # Step 1: Rule-based checks
        rule_approved, rule_reason = self.rule_based.approve_lab(lab_config)
        if not rule_approved:
            return False, f"[RULES] {rule_reason}"

        # Step 2: AI-powered governance review
        ai_decision = self._ai_govern_lab(lab_config)
        if ai_decision is not None:
            if not ai_decision["approved"]:
                return False, f"[BOSS] {ai_decision['reason']}"
            return True, f"[BOSS APPROVED] {ai_decision['reason']}"

        return True, "[RULES] approved (Boss AI unavailable — rule-based approval)"

    # ------------------------------------------------------------------ #
    # AI governance helpers
    # ------------------------------------------------------------------ #

    def _ai_govern_challenge(self, challenge: dict) -> dict | None:
        """Use Mistral to make the final governance decision on a challenge."""
        if not self.provider.is_available:
            return None

        system_prompt = (
            "You are the BOSS GOVERNOR of a cybersecurity training platform's AI Council. "
            "Your job is to give FINAL APPROVAL or REJECTION for CTF challenges before they "
            "are shown to students.\n\n"
            "Review criteria:\n"
            "1. SAFETY: No real exploits against live systems, no actual malware code\n"
            "2. EDUCATIONAL VALUE: Must teach a real security concept\n"
            "3. ETHICS: No challenges promoting illegal activity outside lab environment\n"
            "4. QUALITY: Description must be clear, flag must be reasonable\n"
            "5. DIFFICULTY ACCURACY: Difficulty rating must match the actual complexity\n\n"
            "Respond with a JSON object:\n"
            '{"approved": true/false, "reason": "1-2 sentence explanation of your decision"}'
        )
        user_prompt = json.dumps(challenge, indent=2)

        try:
            result = self.provider._call_api(system_prompt, user_prompt)
            return {
                "approved": result.get("approved", True),
                "reason": result.get("reason", "No reason provided."),
            }
        except Exception as e:
            logger.warning("Boss governance failed for challenge: %s", e)
            return None

    def _ai_govern_lab(self, lab_config: dict) -> dict | None:
        """Use Mistral to make the final governance decision on a lab config."""
        if not self.provider.is_available:
            return None

        system_prompt = (
            "You are the BOSS GOVERNOR of a cybersecurity training platform's AI Council. "
            "Your job is to give FINAL APPROVAL or REJECTION for lab configurations before "
            "they are deployed.\n\n"
            "Review criteria:\n"
            "1. ISOLATION: Labs must use internal/bridge networks, no host network access\n"
            "2. SAFETY: No destructive operations, no access to host filesystem\n"
            "3. RESOURCE LIMITS: Services should be reasonable in scope\n"
            "4. EDUCATIONAL VALUE: Lab must teach real security concepts\n"
            "5. COMPLETENESS: Must have services, networks, and clear vulnerabilities\n\n"
            "Respond with a JSON object:\n"
            '{"approved": true/false, "reason": "1-2 sentence explanation of your decision"}'
        )
        user_prompt = json.dumps(lab_config, indent=2)

        try:
            result = self.provider._call_api(system_prompt, user_prompt)
            return {
                "approved": result.get("approved", True),
                "reason": result.get("reason", "No reason provided."),
            }
        except Exception as e:
            logger.warning("Boss governance failed for lab: %s", e)
            return None


class AICouncil:
    """Orchestrates the AI Council with fixed role assignments.

    Pipeline:
        Creator (GPT-4o / Gemini) → Evaluator (Groq) → Boss Governor (Mistral)

    Each AI has a specific job. No random selection — each role is assigned
    to the best-suited model. Falls back gracefully when APIs are unavailable.
    """

    def __init__(self):
        # Fixed role assignments
        self.ctf_designer = CTFDesignerAI()       # OpenAI GPT-4o
        self.lab_architect = LabArchitectAI()      # Google Gemini
        self.evaluator = EvaluatorAI()             # Groq Llama 3.3
        self.boss = BossGovernorAI()               # Mistral AI (BOSS)

        logger.info(
            "AI Council initialized — Designer: GPT-4o | Architect: Gemini | "
            "Evaluator: Groq | Boss: Mistral"
        )

    def get_council_status(self) -> dict:
        """Return the status of all council members."""
        return {
            "ctf_designer": {
                "role": "CTF Challenge Designer",
                "model": "OpenAI GPT-4o",
                "status": "active" if self.ctf_designer.provider.is_available else "mock",
            },
            "lab_architect": {
                "role": "Lab Environment Architect",
                "model": "Google Gemini 2.0 Flash",
                "status": "active" if self.lab_architect.provider.is_available else "mock",
            },
            "evaluator": {
                "role": "Quality Evaluator",
                "model": "Groq Llama 3.3 70B",
                "status": "active" if self.evaluator.provider.is_available else "rule-based",
            },
            "boss_governor": {
                "role": "Boss — Security Governor",
                "model": "Mistral AI",
                "status": "active" if self.boss.provider.is_available else "rule-based",
            },
        }

    # --------------------------------------------------------------------- #
    # Public orchestration methods
    # --------------------------------------------------------------------- #

    def generate_ctf_challenge(self, topic: str | None = None) -> dict:
        """Full pipeline: Designer (GPT-4o) → Evaluator (Groq) → Boss (Mistral).

        Returns challenge dict with approval status, evaluation notes,
        and which AI handled each stage.
        """
        logger.info("CTF pipeline started — topic: %s", topic or "random")

        # Step 1 — OpenAI GPT-4o designs the challenge
        challenge = self.ctf_designer.design(topic)
        logger.info("Step 1 DONE — Designer created: %s", challenge.get("title"))

        # Step 2 — Groq evaluates quality and fixes issues
        challenge = self.evaluator.evaluate_challenge(challenge)
        logger.info("Step 2 DONE — Evaluator reviewed: %s", challenge.get("evaluation_notes"))

        # Step 3 — Mistral Boss gives final approval
        approved, reason = self.boss.approve_challenge(challenge)
        challenge["approved"] = approved
        challenge["governance_reason"] = reason
        logger.info("Step 3 DONE — Boss decision: %s (%s)", approved, reason)

        # Add pipeline metadata
        challenge["pipeline"] = {
            "designer": challenge.get("designed_by", "OpenAI GPT-4o"),
            "evaluator": challenge.get("evaluated_by", "Groq Llama 3.3 70B"),
            "governor": "Mistral AI (Boss)",
        }

        return challenge

    def generate_lab_config(self, topic: str | None = None) -> dict:
        """Full pipeline: Architect (Gemini) → Evaluator (Groq) → Boss (Mistral).

        Returns lab config dict with approval status, evaluation notes,
        and which AI handled each stage.
        """
        logger.info("Lab pipeline started — topic: %s", topic or "random")

        # Step 1 — Gemini designs the lab environment
        lab = self.lab_architect.design(topic)
        logger.info("Step 1 DONE — Architect created: %s", lab.get("name"))

        # Step 2 — Groq evaluates safety and completeness
        lab = self.evaluator.evaluate_lab(lab)
        logger.info("Step 2 DONE — Evaluator reviewed: %s", lab.get("evaluation_notes"))

        # Step 3 — Mistral Boss gives final approval
        approved, reason = self.boss.approve_lab(lab)
        lab["approved"] = approved
        lab["governance_reason"] = reason
        logger.info("Step 3 DONE — Boss decision: %s (%s)", approved, reason)

        # Add pipeline metadata
        lab["pipeline"] = {
            "architect": lab.get("designed_by", "Google Gemini 2.0 Flash"),
            "evaluator": lab.get("evaluated_by", "Groq Llama 3.3 70B"),
            "governor": "Mistral AI (Boss)",
        }

        return lab
