import random

from app.services.ai.openai_provider import OpenAIProvider
from app.services.ai.claude_provider import ClaudeProvider
from app.services.ai.gemini_provider import GeminiProvider
from app.services.governance import GovernanceLayer


# ---------------------------------------------------------------------------
# Difficulty / points mapping used by the evaluator
# ---------------------------------------------------------------------------
DIFFICULTY_POINTS = {"L1": 100, "L2": 200, "L3": 300}


class LabGeneratorAI:
    """Agent that generates lab ideas and configurations."""

    def generate(self, provider, topic: str | None = None) -> dict:
        """Use the given provider to generate a raw lab configuration."""
        prompt = (
            f"Generate a cybersecurity lab environment about: {topic}"
            if topic
            else "Generate a creative cybersecurity lab environment for training."
        )
        lab = provider.generate_lab_config(prompt)

        # Ensure the lab has a consistent structure
        lab.setdefault("name", "Untitled Lab")
        lab.setdefault("description", "A cybersecurity training lab.")
        lab.setdefault("vulnerabilities", [])
        lab.setdefault("docker_config", {"services": {}, "networks": {}})

        return lab


class CTFDesignerAI:
    """Agent that designs CTF challenges with proper difficulty scaling."""

    def design(self, provider, topic: str | None = None) -> dict:
        """Use the given provider to design an initial CTF challenge."""
        prompt = (
            f"Design a CTF challenge about: {topic}"
            if topic
            else "Design a creative and educational CTF challenge."
        )
        challenge = provider.generate_challenge(prompt)

        # Ensure the challenge has a consistent structure
        challenge.setdefault("title", "Untitled Challenge")
        challenge.setdefault("description", "A cybersecurity challenge.")
        challenge.setdefault("difficulty", "L1")
        challenge.setdefault("flag", "FLAG{default_flag}")
        challenge.setdefault("points", 100)
        challenge.setdefault("category", "misc")

        return challenge


class EvaluatorAI:
    """Agent that evaluates and refines generated content."""

    def evaluate_challenge(self, challenge: dict) -> dict:
        """Evaluate and refine a CTF challenge for quality and consistency.

        - Ensures difficulty is valid (L1/L2/L3).
        - Ensures points match the difficulty.
        - Ensures the flag format is correct.
        - Ensures category is valid.
        - Adds an evaluation_notes field with any adjustments made.
        """
        notes: list[str] = []

        # --- Difficulty validation ---
        valid_difficulties = list(DIFFICULTY_POINTS.keys())
        if challenge.get("difficulty") not in valid_difficulties:
            old = challenge.get("difficulty")
            challenge["difficulty"] = "L1"
            notes.append(f"Adjusted invalid difficulty '{old}' to 'L1'.")

        # --- Points must match difficulty ---
        expected_points = DIFFICULTY_POINTS[challenge["difficulty"]]
        if challenge.get("points") != expected_points:
            old_pts = challenge.get("points")
            challenge["points"] = expected_points
            notes.append(
                f"Corrected points from {old_pts} to {expected_points} "
                f"for difficulty {challenge['difficulty']}."
            )

        # --- Flag format ---
        flag = challenge.get("flag", "")
        if not flag.startswith("FLAG{") or not flag.endswith("}"):
            challenge["flag"] = f"FLAG{{{flag.strip('FLAG{').strip('}')} }}"
            notes.append("Corrected flag format to start with FLAG{ and end with }.")

        # --- Category validation ---
        valid_categories = ["web", "pwn", "crypto", "forensics", "misc", "network", "recon"]
        if challenge.get("category") not in valid_categories:
            old_cat = challenge.get("category")
            challenge["category"] = "misc"
            notes.append(f"Adjusted invalid category '{old_cat}' to 'misc'.")

        # --- Description quality ---
        desc = challenge.get("description", "")
        if len(desc) < 50:
            notes.append("Warning: challenge description is very short; consider elaborating.")

        challenge["evaluation_notes"] = notes if notes else ["No adjustments needed."]
        return challenge

    def evaluate_lab(self, lab_config: dict) -> dict:
        """Evaluate and refine a lab configuration for safety and completeness.

        - Ensures all required fields are present and non-empty.
        - Checks docker_config has at least one service.
        - Checks networks are configured.
        - Adds evaluation_notes.
        """
        notes: list[str] = []

        # --- Required fields ---
        if not lab_config.get("name"):
            lab_config["name"] = "Unnamed Lab"
            notes.append("Added missing lab name.")

        if not lab_config.get("description"):
            lab_config["description"] = "A cybersecurity training lab."
            notes.append("Added missing lab description.")

        if not lab_config.get("vulnerabilities"):
            lab_config["vulnerabilities"] = ["General security misconfiguration"]
            notes.append("Added default vulnerability list (was empty).")

        # --- Docker config checks ---
        docker_cfg = lab_config.get("docker_config", {})
        services = docker_cfg.get("services", {})
        if not services:
            notes.append("Warning: no services defined in docker_config.")
        else:
            for svc_name, svc_cfg in services.items():
                if "image" not in svc_cfg:
                    notes.append(f"Warning: service '{svc_name}' is missing an image.")
                if "networks" not in svc_cfg:
                    notes.append(f"Warning: service '{svc_name}' has no network assigned.")

        networks = docker_cfg.get("networks", {})
        if not networks:
            notes.append("Warning: no networks defined in docker_config.")

        # --- Ensure all networks are isolated by default ---
        for net_name, net_cfg in networks.items():
            if isinstance(net_cfg, dict) and not net_cfg.get("internal", False):
                notes.append(
                    f"Note: network '{net_name}' is not marked internal. "
                    "Consider isolating lab networks."
                )

        lab_config["evaluation_notes"] = notes if notes else ["Lab configuration looks good."]
        return lab_config


class AICouncil:
    """Orchestrates multiple AI agents to generate and approve content.

    The council coordinates three specialised agents (LabGeneratorAI,
    CTFDesignerAI, EvaluatorAI) and three AI providers (OpenAI, Claude,
    Gemini).  When no API keys are configured the providers automatically
    return high-quality mock data, so the council works fully offline.
    """

    def __init__(self):
        self.lab_generator = LabGeneratorAI()
        self.ctf_designer = CTFDesignerAI()
        self.evaluator = EvaluatorAI()
        self.governance = GovernanceLayer()

        # Initialise providers -- they each handle missing API keys gracefully
        self.providers = [OpenAIProvider(), ClaudeProvider(), GeminiProvider()]

    def _pick_provider(self):
        """Return a random provider (may or may not have a live API key)."""
        return random.choice(self.providers)

    # --------------------------------------------------------------------- #
    # Public orchestration methods
    # --------------------------------------------------------------------- #

    def generate_ctf_challenge(self, topic: str | None = None) -> dict:
        """Full pipeline: design -> evaluate -> govern -> return challenge.

        Returns a dict with the challenge fields plus ``approved`` (bool),
        ``governance_reason`` (str), and ``evaluation_notes`` (list[str]).
        """
        provider = self._pick_provider()

        # Step 1 -- CTFDesignerAI designs initial challenge
        challenge = self.ctf_designer.design(provider, topic)

        # Step 2 -- EvaluatorAI refines difficulty / scoring / format
        challenge = self.evaluator.evaluate_challenge(challenge)

        # Step 3 -- GovernanceLayer gives final approval
        approved, reason = self.governance.approve_challenge(challenge)
        challenge["approved"] = approved
        challenge["governance_reason"] = reason

        return challenge

    def generate_lab_config(self, topic: str | None = None) -> dict:
        """Full pipeline: generate -> evaluate -> govern -> return lab.

        Returns a dict with the lab fields plus ``approved`` (bool),
        ``governance_reason`` (str), and ``evaluation_notes`` (list[str]).
        """
        provider = self._pick_provider()

        # Step 1 -- LabGeneratorAI generates raw config
        lab = self.lab_generator.generate(provider, topic)

        # Step 2 -- EvaluatorAI checks safety and completeness
        lab = self.evaluator.evaluate_lab(lab)

        # Step 3 -- GovernanceLayer gives final approval
        approved, reason = self.governance.approve_lab(lab)
        lab["approved"] = approved
        lab["governance_reason"] = reason

        return lab
