import json
import os
import random

import httpx

from app.services.ai.base_provider import BaseAIProvider

MOCK_CHALLENGES = [
    {
        "title": "JWT Token Forgery",
        "description": (
            "A web application uses JWT tokens for authentication but the server accepts tokens "
            "signed with the 'none' algorithm. Intercept your JWT, modify the payload to escalate "
            "your privileges to admin, and re-sign it using the 'none' algorithm bypass. Access the "
            "admin endpoint to retrieve the flag."
        ),
        "difficulty": "L1",
        "flag": "FLAG{jwt_n0n3_4lg0_byp4ss}",
        "points": 100,
        "category": "web",
    },
    {
        "title": "Race Condition in Coupon Redemption",
        "description": (
            "An e-commerce application allows users to redeem a single-use discount coupon. However, "
            "the application does not properly handle concurrent requests. Exploit this race condition "
            "by sending multiple redemption requests simultaneously to apply the coupon more than once. "
            "Drain the store credit to zero to reveal the flag."
        ),
        "difficulty": "L2",
        "flag": "FLAG{r4c3_c0nd1t10n_c0up0n_4bus3}",
        "points": 200,
        "category": "web",
    },
    {
        "title": "Insecure Deserialization RCE",
        "description": (
            "A Java web application deserializes user-supplied objects from cookies without validation. "
            "Craft a malicious serialized object that exploits the Apache Commons Collections gadget "
            "chain to achieve remote code execution. Read the flag file at /opt/secret/flag.txt on "
            "the target server."
        ),
        "difficulty": "L3",
        "flag": "FLAG{d3s3r14l1z4t10n_rc3_g4dg3t}",
        "points": 300,
        "category": "pwn",
    },
    {
        "title": "API Key Exposure in JavaScript",
        "description": (
            "A single-page application embeds API keys directly in its minified JavaScript bundle. "
            "Analyze the JavaScript source maps and network requests to find the exposed API key. "
            "Use the key to access the internal admin API and retrieve the flag from the /api/admin/flag endpoint."
        ),
        "difficulty": "L1",
        "flag": "FLAG{4p1_k3y_3xp0s3d_1n_js}",
        "points": 100,
        "category": "web",
    },
    {
        "title": "DNS Rebinding Attack",
        "description": (
            "A web application validates that webhook URLs point to external hosts, but the check "
            "happens at request time only once. Set up a DNS rebinding attack where your domain "
            "initially resolves to a public IP (passing validation) then switches to 127.0.0.1 "
            "to access the internal admin panel. The flag is on the internal dashboard."
        ),
        "difficulty": "L3",
        "flag": "FLAG{dns_r3b1nd1ng_1nt3rn4l_4cc3ss}",
        "points": 300,
        "category": "network",
    },
    {
        "title": "GraphQL Introspection Data Leak",
        "description": (
            "A GraphQL API has introspection enabled in production. Use introspection queries to "
            "discover hidden mutations and types. Find the deprecated 'adminSecretNotes' query that "
            "was left accessible and use it to extract sensitive data containing the flag."
        ),
        "difficulty": "L2",
        "flag": "FLAG{gr4phql_1ntr0sp3ct10n_l34k}",
        "points": 200,
        "category": "web",
    },
]

MOCK_LABS = [
    {
        "name": "API Security Testing Lab",
        "description": (
            "A microservices-based API environment with multiple security flaws. Practice exploiting "
            "broken authentication, excessive data exposure, lack of rate limiting, and injection "
            "attacks across REST and GraphQL endpoints."
        ),
        "vulnerabilities": [
            "Broken Object Level Authorization (BOLA/IDOR)",
            "Mass Assignment via unvalidated input",
            "GraphQL introspection and batching attacks",
            "JWT algorithm confusion",
            "Rate limiting bypass",
        ],
        "docker_config": {
            "services": {
                "api-gateway": {
                    "image": "cyberrange/vuln-api-gateway:latest",
                    "ports": ["8080:8080"],
                    "environment": {"JWT_SECRET": "weak_secret"},
                    "networks": ["lab-net"],
                },
                "graphql": {
                    "image": "cyberrange/vuln-graphql:latest",
                    "ports": ["4000:4000"],
                    "networks": ["lab-net"],
                },
                "db": {
                    "image": "postgres:15",
                    "environment": {
                        "POSTGRES_PASSWORD": "lab_pass",
                        "POSTGRES_DB": "api_lab",
                    },
                    "networks": ["lab-net"],
                },
            },
            "networks": {"lab-net": {"driver": "bridge", "internal": True}},
        },
    },
    {
        "name": "Container Escape Training Lab",
        "description": (
            "A deliberately misconfigured container environment where students practice container "
            "breakout techniques. Exploit privileged containers, mounted Docker sockets, and "
            "kernel vulnerabilities to escape to the host."
        ),
        "vulnerabilities": [
            "Privileged container with host PID namespace",
            "Mounted Docker socket inside container",
            "Writable host filesystem mount",
            "Capabilities misuse (CAP_SYS_ADMIN)",
        ],
        "docker_config": {
            "services": {
                "target": {
                    "image": "cyberrange/container-escape:latest",
                    "ports": ["2222:22"],
                    "networks": ["lab-net"],
                },
            },
            "networks": {"lab-net": {"driver": "bridge", "internal": True}},
        },
    },
]


class GroqProvider(BaseAIProvider):
    """AI provider using Groq's API (fast inference for open-source models) with mock fallback."""

    def __init__(self):
        self.api_key = os.environ.get("GROQ_API_KEY")
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = "llama-3.3-70b-versatile"

    @property
    def is_available(self) -> bool:
        return self.api_key is not None and self.api_key != ""

    def _call_api(self, system_prompt: str, user_prompt: str) -> dict:
        """Call Groq chat completions API (OpenAI-compatible) and parse JSON from the response."""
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
            "Focus on diverse cybersecurity topics including API security, container security, and modern web attacks."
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
            "Focus on modern security scenarios like API abuse, container escape, and cloud misconfig."
        )
        try:
            return self._call_api(system_prompt, prompt)
        except Exception:
            return random.choice(MOCK_LABS).copy()
