import json
import os
import random

import httpx

from app.services.ai.base_provider import BaseAIProvider

MOCK_CHALLENGES = [
    {
        "title": "RSA Weak Exponent Attack",
        "description": (
            "An RSA encryption system uses a small public exponent (e=3) with no padding. "
            "You have intercepted an encrypted message and the public key. Since the plaintext "
            "is small relative to the modulus, you can recover it by computing the cube root of "
            "the ciphertext. Decrypt the message to reveal the flag."
        ),
        "difficulty": "L1",
        "flag": "FLAG{rs4_sm4ll_3xp0n3nt_4tt4ck}",
        "points": 100,
        "category": "crypto",
    },
    {
        "title": "Buffer Overflow Shellcode Injection",
        "description": (
            "A vulnerable C program reads user input into a fixed-size stack buffer without bounds "
            "checking. The binary has no stack canaries, NX is disabled, and ASLR is off. Craft a "
            "payload that overflows the buffer, overwrites the return address, and redirects "
            "execution to your shellcode to spawn a shell and read /flag.txt."
        ),
        "difficulty": "L2",
        "flag": "FLAG{st4ck_sm4sh_sh3llc0d3_w1n}",
        "points": 200,
        "category": "pwn",
    },
    {
        "title": "Memory Forensics - Malware Analysis",
        "description": (
            "A Windows system has been compromised. You are given a memory dump captured during the "
            "incident. Use Volatility to analyze running processes, network connections, and injected "
            "code. Identify the malicious process, extract the C2 server address, and reconstruct "
            "the exfiltrated data. The flag is embedded in the C2 communication."
        ),
        "difficulty": "L3",
        "flag": "FLAG{v0l4t1l1ty_m3m0ry_f0r3ns1cs}",
        "points": 300,
        "category": "forensics",
    },
    {
        "title": "XOR Cipher Frequency Analysis",
        "description": (
            "A file has been encrypted with a repeating XOR key. You know the plaintext is English "
            "prose. Use frequency analysis and known-plaintext techniques to determine the key "
            "length (using the Index of Coincidence or Hamming distance), then recover each key "
            "byte. Decrypt the file to find the flag hidden in the text."
        ),
        "difficulty": "L1",
        "flag": "FLAG{x0r_fr3qu3ncy_4n4lys1s_ez}",
        "points": 100,
        "category": "crypto",
    },
    {
        "title": "Return-Oriented Programming Chain",
        "description": (
            "A binary has NX enabled (no executable stack) but no PIE or stack canaries. Use "
            "return-oriented programming to chain existing code gadgets and call system('/bin/sh'). "
            "The binary includes a convenient set of gadgets including pop rdi; ret and a reference "
            "to /bin/sh in the data section. Build your ROP chain and read /flag.txt."
        ),
        "difficulty": "L3",
        "flag": "FLAG{r0p_ch41n_g4dg3t_m4st3r}",
        "points": 300,
        "category": "pwn",
    },
    {
        "title": "Disk Image Recovery",
        "description": (
            "A USB drive's filesystem has been intentionally corrupted by an insider threat. You are "
            "provided with a raw disk image. Use file carving tools like foremost or scalpel to "
            "recover deleted files. Among the recovered documents, find the classified PDF that "
            "contains the flag in its metadata."
        ),
        "difficulty": "L2",
        "flag": "FLAG{d1sk_c4rv1ng_r3c0v3ry_pr0}",
        "points": 200,
        "category": "forensics",
    },
]

MOCK_LABS = [
    {
        "name": "Binary Exploitation Training Ground",
        "description": (
            "A series of vulnerable binaries with progressively harder exploitation techniques. "
            "Start with basic buffer overflows, advance to format string attacks, and finish "
            "with heap exploitation and ROP chains."
        ),
        "vulnerabilities": [
            "Stack buffer overflow with shellcode injection",
            "Format string vulnerability for arbitrary write",
            "Heap overflow with use-after-free",
            "Return-oriented programming bypass of NX",
        ],
        "docker_config": {
            "services": {
                "pwn-challenges": {
                    "image": "cyberrange/pwn-lab:latest",
                    "ports": ["9001:9001", "9002:9002", "9003:9003"],
                    "cap_add": ["SYS_PTRACE"],
                    "security_opt": ["seccomp=unconfined"],
                    "networks": ["lab-net"],
                },
                "gdb-server": {
                    "image": "cyberrange/gdb-server:latest",
                    "ports": ["1234:1234"],
                    "networks": ["lab-net"],
                },
            },
            "networks": {"lab-net": {"driver": "bridge", "internal": True}},
        },
    },
    {
        "name": "Cryptography Challenges Lab",
        "description": (
            "An environment focused on cryptographic attacks. Crack weak implementations of "
            "classical and modern ciphers, exploit padding oracles, and break flawed key "
            "exchange protocols."
        ),
        "vulnerabilities": [
            "Weak RSA key generation with small primes",
            "AES-CBC padding oracle attack",
            "Diffie-Hellman with small subgroup",
            "PRNG with predictable seed",
        ],
        "docker_config": {
            "services": {
                "crypto-server": {
                    "image": "cyberrange/crypto-lab:latest",
                    "ports": ["5000:5000"],
                    "environment": {"CHALLENGE_MODE": "progressive"},
                    "networks": ["lab-net"],
                },
            },
            "networks": {"lab-net": {"driver": "bridge", "internal": True}},
        },
    },
]


class ClaudeProvider(BaseAIProvider):
    """AI provider using Anthropic's Claude API with mock fallback."""

    def __init__(self):
        self.api_key = os.environ.get("ANTHROPIC_API_KEY")
        self.base_url = "https://api.anthropic.com/v1"
        self.model = "claude-sonnet-4-20250514"

    @property
    def is_available(self) -> bool:
        return self.api_key is not None and self.api_key != ""

    def _call_api(self, system_prompt: str, user_prompt: str) -> dict:
        """Call Claude messages API and parse JSON from the response."""
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "max_tokens": 2048,
            "system": system_prompt,
            "messages": [
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.8,
        }
        response = httpx.post(
            f"{self.base_url}/messages",
            headers=headers,
            json=payload,
            timeout=60.0,
        )
        response.raise_for_status()
        content = response.json()["content"][0]["text"]
        # Extract JSON from response (Claude may wrap it in markdown code blocks)
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        return json.loads(content.strip())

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
            "Focus on cryptography, binary exploitation, and forensics topics. "
            "Return ONLY valid JSON, no additional text."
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
            "Focus on binary exploitation, cryptography, and forensics labs. "
            "Return ONLY valid JSON, no additional text."
        )
        try:
            return self._call_api(system_prompt, prompt)
        except Exception:
            return random.choice(MOCK_LABS).copy()
