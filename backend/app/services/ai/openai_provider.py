import json
import os
import random

import httpx

from app.services.ai.base_provider import BaseAIProvider

MOCK_CHALLENGES = [
    {
        "title": "SQL Injection Login Bypass",
        "description": (
            "A vulnerable web application uses unsanitized user input in its SQL queries. "
            "Your goal is to bypass the login form and retrieve the admin flag from the database. "
            "The application runs on a PHP backend with MySQL. Inspect the login form, craft a "
            "payload that manipulates the SQL query, and extract the flag."
        ),
        "difficulty": "L1",
        "flag": "FLAG{sql_1nj3ct10n_m4st3r_2024}",
        "points": 100,
        "category": "web",
    },
    {
        "title": "Reflected XSS in Search",
        "description": (
            "A search feature on a web application reflects user input without proper sanitization. "
            "Exploit this reflected XSS vulnerability to steal the admin's session cookie. The admin "
            "bot visits any URL you submit. Craft a payload that exfiltrates the cookie to your "
            "controlled server endpoint at /collect."
        ),
        "difficulty": "L1",
        "flag": "FLAG{r3fl3ct3d_xss_c00k13_th13f}",
        "points": 100,
        "category": "web",
    },
    {
        "title": "CSRF Token Forgery",
        "description": (
            "A banking application implements CSRF protection, but the token validation has a flaw. "
            "The server only checks whether the token is present, not whether it matches the session. "
            "Create a malicious page that, when visited by an authenticated user, transfers funds to "
            "your account. The flag is revealed after a successful transfer."
        ),
        "difficulty": "L2",
        "flag": "FLAG{csrf_t0k3n_f0rg3ry_byp4ss}",
        "points": 200,
        "category": "web",
    },
    {
        "title": "SSRF to Internal Services",
        "description": (
            "An image fetching service allows users to provide a URL to download profile pictures. "
            "The service does not properly validate the target URL. Exploit this SSRF vulnerability "
            "to access the internal metadata service running at http://169.254.169.254 and retrieve "
            "the cloud credentials. The flag is hidden in the IAM role credentials."
        ),
        "difficulty": "L2",
        "flag": "FLAG{ssrf_cl0ud_m3t4d4t4_l34k}",
        "points": 200,
        "category": "web",
    },
    {
        "title": "Path Traversal to Source Code",
        "description": (
            "A file download endpoint serves static resources from a restricted directory. However, "
            "the path sanitization is incomplete and can be bypassed with double-encoding. Use path "
            "traversal techniques to read the application source code and find the hardcoded flag "
            "in the server configuration file located at /etc/app/config.yml."
        ),
        "difficulty": "L2",
        "flag": "FLAG{p4th_tr4v3rs4l_d0ubl3_3nc0d3}",
        "points": 200,
        "category": "web",
    },
    {
        "title": "Blind SQL Injection with Time-Based Extraction",
        "description": (
            "A product search API is vulnerable to blind SQL injection. The application does not "
            "return SQL errors or data differences, but you can observe response time variations. "
            "Use time-based blind SQL injection to extract the admin password hash from the users "
            "table character by character. Crack the hash to obtain the flag."
        ),
        "difficulty": "L3",
        "flag": "FLAG{bl1nd_sql1_t1m3_b4s3d_3xtr4ct}",
        "points": 300,
        "category": "web",
    },
]

MOCK_LABS = [
    {
        "name": "Web Application Penetration Testing Lab",
        "description": (
            "A multi-tier web application environment with a vulnerable frontend, API server, "
            "and database. Practice common web vulnerabilities including injection flaws, broken "
            "authentication, and security misconfigurations."
        ),
        "vulnerabilities": [
            "SQL Injection in login and search",
            "Reflected and Stored XSS",
            "Broken authentication with weak session management",
            "Security misconfiguration with exposed debug endpoints",
        ],
        "docker_config": {
            "services": {
                "webapp": {
                    "image": "cyberrange/vuln-webapp:latest",
                    "ports": ["8080:80"],
                    "environment": {"DB_HOST": "db", "DEBUG": "false"},
                    "depends_on": ["db"],
                    "networks": ["lab-net"],
                },
                "db": {
                    "image": "mysql:8.0",
                    "environment": {
                        "MYSQL_ROOT_PASSWORD": "lab_root_pass",
                        "MYSQL_DATABASE": "vulnerable_app",
                    },
                    "networks": ["lab-net"],
                },
            },
            "networks": {"lab-net": {"driver": "bridge", "internal": True}},
        },
    },
    {
        "name": "OWASP Top 10 Training Range",
        "description": (
            "A comprehensive training environment covering the OWASP Top 10 vulnerabilities. "
            "Each service exposes a different class of vulnerability for hands-on practice."
        ),
        "vulnerabilities": [
            "Injection (SQLi, NoSQLi, Command injection)",
            "Broken Access Control with IDOR",
            "Cryptographic Failures with weak hashing",
            "SSRF via URL fetch feature",
            "XML External Entity processing",
        ],
        "docker_config": {
            "services": {
                "juice-shop": {
                    "image": "cyberrange/juice-shop:latest",
                    "ports": ["3000:3000"],
                    "networks": ["lab-net"],
                },
                "api-gateway": {
                    "image": "cyberrange/vuln-api:latest",
                    "ports": ["8081:8080"],
                    "networks": ["lab-net"],
                },
            },
            "networks": {"lab-net": {"driver": "bridge", "internal": True}},
        },
    },
]


class OpenAIProvider(BaseAIProvider):
    """AI provider using OpenAI's API with mock fallback."""

    def __init__(self):
        self.api_key = os.environ.get("OPENAI_API_KEY")
        self.base_url = "https://api.openai.com/v1"
        self.model = "gpt-4o"

    @property
    def is_available(self) -> bool:
        return self.api_key is not None and self.api_key != ""

    def _call_api(self, system_prompt: str, user_prompt: str) -> dict:
        """Call OpenAI chat completions API and parse JSON from the response."""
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
            "Focus on web security topics like SQL injection, XSS, CSRF, SSRF, and path traversal."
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
            "Focus on web application security labs."
        )
        try:
            return self._call_api(system_prompt, prompt)
        except Exception:
            return random.choice(MOCK_LABS).copy()
