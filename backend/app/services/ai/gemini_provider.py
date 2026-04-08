import json
import os
import random

import httpx

from app.services.ai.base_provider import BaseAIProvider

MOCK_CHALLENGES = [
    {
        "title": "Packet Capture Analysis",
        "description": (
            "A network packet capture (PCAP) file has been collected from a compromised network. "
            "Analyze the traffic using Wireshark or tshark to identify suspicious DNS queries. "
            "The attacker is using DNS tunneling to exfiltrate data. Decode the subdomain labels "
            "as hex-encoded bytes and reassemble them to recover the flag."
        ),
        "difficulty": "L1",
        "flag": "FLAG{dn5_tunn3l_3xf1ltr4t10n}",
        "points": 100,
        "category": "network",
    },
    {
        "title": "OSINT - Social Media Footprint",
        "description": (
            "An anonymous threat actor has been posting on multiple social media platforms. Using "
            "only publicly available information, correlate their accounts across platforms using "
            "username patterns, posting times, and writing style. Their oldest account contains "
            "a base64-encoded message in the bio that decodes to the flag."
        ),
        "difficulty": "L1",
        "flag": "FLAG{0s1nt_s0c14l_c0rr3l4t10n}",
        "points": 100,
        "category": "recon",
    },
    {
        "title": "Steganography - Hidden in Plain Sight",
        "description": (
            "An innocuous-looking PNG image has been posted on a forum by a suspected insider. "
            "The image contains hidden data embedded using LSB steganography in the red channel. "
            "Extract the least significant bits from each red pixel value, convert the resulting "
            "bitstream to ASCII text, and reveal the hidden flag."
        ),
        "difficulty": "L2",
        "flag": "FLAG{lsb_st3g4n0_r3d_ch4nn3l}",
        "points": 200,
        "category": "misc",
    },
    {
        "title": "Network Pivoting Through Compromised Host",
        "description": (
            "You have gained access to a DMZ host through an exposed service. From this foothold, "
            "you need to pivot into the internal network. Enumerate internal hosts using the "
            "compromised machine, find a vulnerable service on the internal database server, and "
            "extract the flag stored in the admin credentials table."
        ),
        "difficulty": "L3",
        "flag": "FLAG{n3tw0rk_p1v0t_1nt3rn4l_pwn}",
        "points": 300,
        "category": "network",
    },
    {
        "title": "Audio Steganography Decoding",
        "description": (
            "A WAV audio file has been intercepted. It sounds like static noise, but spectrogram "
            "analysis reveals a hidden image when viewed in frequency domain. Use a tool like "
            "Sonic Visualiser or Audacity to view the spectrogram. The image contains a QR code "
            "that, when scanned, reveals the flag."
        ),
        "difficulty": "L2",
        "flag": "FLAG{sp3ctr0gr4m_qr_4ud10_h1d3}",
        "points": 200,
        "category": "misc",
    },
    {
        "title": "Geolocation from Metadata",
        "description": (
            "A series of photographs have been leaked from a secure facility. The images still "
            "contain EXIF metadata including GPS coordinates, camera model, and timestamps. "
            "Cross-reference the geolocation data with satellite imagery to identify the facility. "
            "The flag is the concatenation of the latitude and longitude rounded to 2 decimal "
            "places in the format FLAG{lat_lon}."
        ),
        "difficulty": "L1",
        "flag": "FLAG{3x1f_g30l0c4t10n_m3t4d4t4}",
        "points": 100,
        "category": "recon",
    },
]

MOCK_LABS = [
    {
        "name": "Network Security Analysis Lab",
        "description": (
            "A simulated corporate network with multiple segments, firewalls, and services. "
            "Practice network reconnaissance, traffic analysis, and pivoting techniques in "
            "a realistic multi-subnet environment."
        ),
        "vulnerabilities": [
            "Unencrypted protocols leaking credentials (FTP, Telnet, HTTP)",
            "Misconfigured firewall rules allowing lateral movement",
            "ARP spoofing susceptibility on the LAN segment",
            "DNS zone transfer enabled on internal DNS server",
        ],
        "docker_config": {
            "services": {
                "router": {
                    "image": "cyberrange/network-router:latest",
                    "ports": ["8443:443"],
                    "networks": ["dmz", "internal", "management"],
                    "cap_add": ["NET_ADMIN"],
                },
                "webserver": {
                    "image": "cyberrange/vuln-httpd:latest",
                    "ports": ["80:80"],
                    "networks": ["dmz"],
                },
                "internal-db": {
                    "image": "cyberrange/vuln-postgres:latest",
                    "networks": ["internal"],
                    "environment": {"POSTGRES_PASSWORD": "weakpass123"},
                },
                "dns-server": {
                    "image": "cyberrange/vuln-dns:latest",
                    "networks": ["internal"],
                    "ports": ["53:53/udp"],
                },
            },
            "networks": {
                "dmz": {"driver": "bridge", "internal": False},
                "internal": {"driver": "bridge", "internal": True},
                "management": {"driver": "bridge", "internal": True},
            },
        },
    },
    {
        "name": "OSINT and Reconnaissance Lab",
        "description": (
            "A self-contained environment simulating public-facing assets for reconnaissance "
            "training. Includes mock websites, DNS records, email servers, and social media "
            "profiles for practicing open-source intelligence gathering."
        ),
        "vulnerabilities": [
            "Exposed directory listings with sensitive files",
            "DNS records revealing internal infrastructure",
            "Metadata in published documents leaking usernames",
            "Robots.txt disclosing hidden admin paths",
        ],
        "docker_config": {
            "services": {
                "target-website": {
                    "image": "cyberrange/osint-target:latest",
                    "ports": ["8080:80"],
                    "networks": ["lab-net"],
                },
                "mail-server": {
                    "image": "cyberrange/vuln-mail:latest",
                    "ports": ["25:25", "143:143"],
                    "networks": ["lab-net"],
                },
                "dns": {
                    "image": "cyberrange/mock-dns:latest",
                    "ports": ["5353:53/udp"],
                    "networks": ["lab-net"],
                },
            },
            "networks": {"lab-net": {"driver": "bridge", "internal": True}},
        },
    },
]


class GeminiProvider(BaseAIProvider):
    """AI provider using Google's Gemini API with mock fallback."""

    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.model = "gemini-2.0-flash"

    @property
    def is_available(self) -> bool:
        return self.api_key is not None and self.api_key != ""

    def _call_api(self, system_prompt: str, user_prompt: str) -> dict:
        """Call Gemini generateContent API and parse JSON from the response."""
        url = f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}"
        payload = {
            "system_instruction": {
                "parts": [{"text": system_prompt}],
            },
            "contents": [
                {
                    "parts": [{"text": user_prompt}],
                }
            ],
            "generationConfig": {
                "temperature": 0.8,
                "responseMimeType": "application/json",
            },
        }
        response = httpx.post(url, json=payload, timeout=60.0)
        response.raise_for_status()
        content = response.json()["candidates"][0]["content"]["parts"][0]["text"]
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
            "Focus on network security, OSINT, and steganography topics."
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
            "Focus on network security, OSINT, and reconnaissance labs."
        )
        try:
            return self._call_api(system_prompt, prompt)
        except Exception:
            return random.choice(MOCK_LABS).copy()
