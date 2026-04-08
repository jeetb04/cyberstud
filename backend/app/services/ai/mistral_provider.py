import json
import os
import random

import httpx

from app.services.ai.base_provider import BaseAIProvider

MOCK_CHALLENGES = [
    {
        "title": "LDAP Injection in User Search",
        "description": (
            "A corporate directory application allows employees to search for colleagues by name. "
            "The search input is directly concatenated into an LDAP query without sanitization. "
            "Craft an LDAP injection payload to bypass the search filter and extract the admin "
            "user's description field, which contains the flag."
        ),
        "difficulty": "L2",
        "flag": "FLAG{ld4p_1nj3ct10n_d1r3ct0ry_l34k}",
        "points": 200,
        "category": "web",
    },
    {
        "title": "Weak Random Token Generation",
        "description": (
            "A password reset feature generates tokens using Python's random module seeded with "
            "the current Unix timestamp truncated to seconds. Observe the timing of your own reset "
            "request, predict the seed, and generate the admin's reset token to take over the "
            "account. The flag is displayed on the admin profile page."
        ),
        "difficulty": "L2",
        "flag": "FLAG{w34k_prng_t0k3n_pr3d1ct10n}",
        "points": 200,
        "category": "crypto",
    },
    {
        "title": "Command Injection via Filename",
        "description": (
            "A document conversion service processes uploaded files using a shell command that "
            "includes the original filename. Upload a file with a specially crafted name containing "
            "shell metacharacters to inject an arbitrary command. Read /opt/flag.txt from the "
            "server to capture the flag."
        ),
        "difficulty": "L1",
        "flag": "FLAG{cmd_1nj3ct10n_f1l3n4m3}",
        "points": 100,
        "category": "pwn",
    },
    {
        "title": "Prototype Pollution to RCE",
        "description": (
            "A Node.js application uses a vulnerable deep-merge library that allows prototype "
            "pollution via user-controlled JSON input. Exploit this to pollute Object.prototype "
            "and achieve remote code execution through the EJS template engine's opts.outputFunctionName "
            "gadget. Read the flag from the environment variable FLAG."
        ),
        "difficulty": "L3",
        "flag": "FLAG{pr0t0typ3_p0llut10n_2_rc3}",
        "points": 300,
        "category": "pwn",
    },
    {
        "title": "HTTP Request Smuggling",
        "description": (
            "A web application sits behind a reverse proxy that uses Content-Length while the "
            "backend uses Transfer-Encoding. Exploit this CL.TE desync to smuggle a request that "
            "accesses the internal /admin/flag endpoint, bypassing the proxy's access control rules."
        ),
        "difficulty": "L3",
        "flag": "FLAG{http_sm uggl1ng_cl_t3_d3sync}",
        "points": 300,
        "category": "web",
    },
    {
        "title": "Insecure Direct Object Reference",
        "description": (
            "A file sharing platform uses sequential numeric IDs to reference uploaded documents. "
            "The application checks authentication but not authorization — any logged-in user can "
            "access any document by changing the ID parameter. Enumerate document IDs to find the "
            "confidential report containing the flag."
        ),
        "difficulty": "L1",
        "flag": "FLAG{1d0r_s3qu3nt14l_1d_l34k}",
        "points": 100,
        "category": "web",
    },
]

MOCK_LABS = [
    {
        "name": "Identity & Access Control Lab",
        "description": (
            "A multi-service environment focusing on authentication and authorization flaws. "
            "Practice exploiting broken access control, privilege escalation, IDOR, and "
            "insecure session management across a realistic corporate application stack."
        ),
        "vulnerabilities": [
            "IDOR via predictable resource IDs",
            "Horizontal privilege escalation",
            "Broken function-level authorization",
            "Insecure session fixation",
            "Missing re-authentication for sensitive actions",
        ],
        "docker_config": {
            "services": {
                "webapp": {
                    "image": "cyberrange/vuln-iam:latest",
                    "ports": ["8080:8080"],
                    "environment": {"SESSION_SECRET": "weak"},
                    "networks": ["lab-net"],
                },
                "auth-service": {
                    "image": "cyberrange/vuln-auth:latest",
                    "ports": ["8081:8081"],
                    "networks": ["lab-net"],
                },
                "db": {
                    "image": "postgres:15",
                    "environment": {
                        "POSTGRES_PASSWORD": "lab_pass",
                        "POSTGRES_DB": "iam_lab",
                    },
                    "networks": ["lab-net"],
                },
            },
            "networks": {"lab-net": {"driver": "bridge", "internal": True}},
        },
    },
    {
        "name": "Cryptographic Failures Lab",
        "description": (
            "A lab environment showcasing common cryptographic mistakes. Students exploit weak "
            "hashing, broken encryption implementations, hardcoded secrets, and insufficient "
            "transport layer security."
        ),
        "vulnerabilities": [
            "MD5 password hashing without salt",
            "ECB mode encryption leaking patterns",
            "Hardcoded encryption keys in source code",
            "Padding oracle attack on CBC mode",
        ],
        "docker_config": {
            "services": {
                "crypto-app": {
                    "image": "cyberrange/vuln-crypto:latest",
                    "ports": ["9090:9090"],
                    "networks": ["lab-net"],
                },
            },
            "networks": {"lab-net": {"driver": "bridge", "internal": True}},
        },
    },
]


class MistralProvider(BaseAIProvider):
    """AI provider using Mistral AI's API with mock fallback."""

    def __init__(self):
        self.api_key = os.environ.get("MISTRAL_API_KEY")
        self.base_url = "https://api.mistral.ai/v1"
        self.model = "mistral-small-latest"

    @property
    def is_available(self) -> bool:
        return self.api_key is not None and self.api_key != ""

    def _call_api(self, system_prompt: str, user_prompt: str) -> dict:
        """Call Mistral chat completions API and parse JSON from the response."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.8,
            "response_format": {"type": "json_object"},
        }
        response = httpx.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60.0,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return json.loads(content)

    def generate_challenge(self, prompt: str) -> dict:
        if not self.is_available:
            return random.choice(MOCK_CHALLENGES).copy()

        system_prompt = (
            "You are a CTF challenge designer specializing in cybersecurity. "
            "Generate a CTF challenge as a JSON object with exactly these fields: "
            "title (string), description (string, detailed scenario), difficulty (one of L1, L2, L3), "
            "flag (string, must start with FLAG{ and end with }), "
            "points (integer: L1=100, L2=200, L3=300), "
            "category (one of: web, pwn, crypto, forensics, misc, network, recon). "
            "Focus on advanced topics like injection attacks, cryptographic flaws, and access control."
        )
        try:
            return self._call_api(system_prompt, prompt)
        except Exception:
            return random.choice(MOCK_CHALLENGES).copy()

    def generate_lab_config(self, prompt: str) -> dict:
        if not self.is_available:
            return random.choice(MOCK_LABS).copy()

        system_prompt = (
            "You are a cybersecurity lab architect. Generate a lab configuration as a JSON object "
            "with exactly these fields: name (string), description (string), "
            "vulnerabilities (list of strings describing each vulnerability), "
            "docker_config (object with services and networks for docker-compose). "
            "Each service should have image, ports, environment, and networks. "
            "Focus on identity, access control, and cryptographic security scenarios."
        )
        try:
            return self._call_api(system_prompt, prompt)
        except Exception:
            return random.choice(MOCK_LABS).copy()
