from abc import ABC, abstractmethod


class BaseAIProvider(ABC):
    @abstractmethod
    def generate_challenge(self, prompt: str) -> dict:
        """Generate a CTF challenge from prompt.

        Returns dict with title, description, difficulty, flag, points, category.
        """
        pass

    @abstractmethod
    def generate_lab_config(self, prompt: str) -> dict:
        """Generate a lab configuration from prompt.

        Returns dict with name, description, vulnerabilities, docker_config.
        """
        pass
