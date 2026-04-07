import re


class GovernanceLayer:
    """Final approval system for AI-generated content.

    Validates structure, enforces flag format, checks difficulty/points
    alignment, and blocks dangerous commands before any content is
    delivered to users.
    """

    BLOCKED_COMMANDS = [
        "rm -rf",
        "mkfs",
        "dd if=",
        ":(){:|:&};:",
        "shutdown",
        "reboot",
        "format c:",
    ]

    REQUIRED_FIELDS_CHALLENGE = [
        "title",
        "description",
        "difficulty",
        "flag",
        "points",
        "category",
    ]
    REQUIRED_FIELDS_LAB = ["name", "description", "vulnerabilities"]

    VALID_DIFFICULTIES = ["L1", "L2", "L3"]
    VALID_CATEGORIES = ["web", "pwn", "crypto", "forensics", "misc", "network", "recon"]

    DIFFICULTY_POINTS = {"L1": 100, "L2": 200, "L3": 300}

    # ------------------------------------------------------------------ #
    # Challenge approval
    # ------------------------------------------------------------------ #

    def approve_challenge(self, challenge: dict) -> tuple[bool, str]:
        """Validate a CTF challenge dict.

        Returns ``(approved, reason)`` where *reason* is ``"approved"`` on
        success or a description of the first failing check on failure.
        """
        # Required fields
        for field in self.REQUIRED_FIELDS_CHALLENGE:
            if field not in challenge or challenge[field] is None:
                return False, f"Missing required field: {field}"
            if isinstance(challenge[field], str) and not challenge[field].strip():
                return False, f"Field '{field}' is empty"

        # Difficulty
        if challenge["difficulty"] not in self.VALID_DIFFICULTIES:
            return (
                False,
                f"Invalid difficulty '{challenge['difficulty']}'. "
                f"Must be one of {self.VALID_DIFFICULTIES}",
            )

        # Points must match difficulty
        expected_points = self.DIFFICULTY_POINTS[challenge["difficulty"]]
        if challenge["points"] != expected_points:
            return (
                False,
                f"Points mismatch: difficulty {challenge['difficulty']} expects "
                f"{expected_points} points, got {challenge['points']}",
            )

        # Flag format
        flag = challenge["flag"]
        if not flag.startswith("FLAG{") or not flag.endswith("}"):
            return False, "Flag must start with 'FLAG{' and end with '}'"

        # Category
        if challenge["category"] not in self.VALID_CATEGORIES:
            return (
                False,
                f"Invalid category '{challenge['category']}'. "
                f"Must be one of {self.VALID_CATEGORIES}",
            )

        # Blocked commands in description
        blocked = self._find_blocked_commands(challenge.get("description", ""))
        if blocked:
            return False, f"Description contains blocked command(s): {blocked}"

        return True, "approved"

    # ------------------------------------------------------------------ #
    # Lab approval
    # ------------------------------------------------------------------ #

    def approve_lab(self, lab_config: dict) -> tuple[bool, str]:
        """Validate a lab configuration dict.

        Returns ``(approved, reason)``.
        """
        # Required fields
        for field in self.REQUIRED_FIELDS_LAB:
            if field not in lab_config or lab_config[field] is None:
                return False, f"Missing required field: {field}"
            if isinstance(lab_config[field], str) and not lab_config[field].strip():
                return False, f"Field '{field}' is empty"

        # Vulnerabilities should be a non-empty list
        vulns = lab_config.get("vulnerabilities", [])
        if not isinstance(vulns, list) or len(vulns) == 0:
            return False, "vulnerabilities must be a non-empty list"

        # Check all string fields for blocked commands
        blocked = self._find_blocked_commands_in_config(lab_config)
        if blocked:
            return False, f"Lab config contains blocked command(s): {blocked}"

        return True, "approved"

    # ------------------------------------------------------------------ #
    # Sanitisation
    # ------------------------------------------------------------------ #

    def sanitize_content(self, content: str) -> str:
        """Remove any blocked commands from the given content string."""
        sanitized = content
        for cmd in self.BLOCKED_COMMANDS:
            # Use case-insensitive replacement for safety
            pattern = re.compile(re.escape(cmd), re.IGNORECASE)
            sanitized = pattern.sub("[BLOCKED]", sanitized)
        return sanitized

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #

    def _find_blocked_commands(self, text: str) -> list[str]:
        """Return a list of blocked commands found in *text*."""
        found: list[str] = []
        lower_text = text.lower()
        for cmd in self.BLOCKED_COMMANDS:
            if cmd.lower() in lower_text:
                found.append(cmd)
        return found

    def _find_blocked_commands_in_config(self, config: dict) -> list[str]:
        """Recursively search all string values in *config* for blocked commands."""
        found: list[str] = []
        self._walk_config(config, found)
        return found

    def _walk_config(self, obj, found: list[str]) -> None:
        """Recursively walk a nested structure looking for blocked commands."""
        if isinstance(obj, str):
            found.extend(self._find_blocked_commands(obj))
        elif isinstance(obj, dict):
            for value in obj.values():
                self._walk_config(value, found)
        elif isinstance(obj, (list, tuple)):
            for item in obj:
                self._walk_config(item, found)
