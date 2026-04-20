"""
CyberShishya AI Assistant — Multi-Model Personal AI Assistant
Inspired by OpenClaw's multi-LLM orchestration approach.

Uses all 5 AI providers as a Council of experts:
  - OpenAI GPT-4o        → General cybersecurity mentor, web security expert
  - Anthropic Claude      → Deep analysis, code review, exploit explanation
  - Google Gemini Flash   → Quick answers, network/OSINT guidance
  - Groq Llama 3.3 70B   → Fast evaluation, hints, quick lookups
  - Mistral AI            → Security governance, policy, compliance

Modes:
  1. SINGLE   — Route to the best model for the query
  2. COUNCIL  — Ask all models, synthesize consensus answer
  3. DEBATE   — Models discuss and challenge each other's answers
  4. MENTOR   — Adaptive cybersecurity tutoring with Socratic method
"""

import json
import os
import asyncio
import logging
import time
from enum import Enum

import httpx

logger = logging.getLogger(__name__)


class AssistantMode(str, Enum):
    SINGLE = "single"
    COUNCIL = "council"
    DEBATE = "debate"
    MENTOR = "mentor"


# ── Model Routing — maps query topics to the best-fit model ──────────────────

ROUTING_RULES = {
    "web": "openai",
    "sql": "openai",
    "xss": "openai",
    "csrf": "openai",
    "injection": "openai",
    "owasp": "openai",
    "api": "openai",
    "authentication": "openai",
    "jwt": "openai",

    "code": "claude",
    "exploit": "claude",
    "binary": "claude",
    "reverse": "claude",
    "malware": "claude",
    "analysis": "claude",
    "explain": "claude",
    "review": "claude",
    "debug": "claude",
    "python": "claude",
    "programming": "claude",

    "network": "gemini",
    "osint": "gemini",
    "recon": "gemini",
    "scan": "gemini",
    "dns": "gemini",
    "packet": "gemini",
    "wireshark": "gemini",
    "nmap": "gemini",

    "hint": "groq",
    "quick": "groq",
    "what is": "groq",
    "define": "groq",
    "list": "groq",
    "compare": "groq",
    "tool": "groq",

    "policy": "mistral",
    "compliance": "mistral",
    "governance": "mistral",
    "risk": "mistral",
    "framework": "mistral",
    "mitre": "mistral",
    "nist": "mistral",
    "iso": "mistral",
}

MODEL_PERSONAS = {
    "openai": {
        "name": "Arjun",
        "title": "Web Security Guru",
        "model": "OpenAI GPT-4o",
        "icon": "shield",
        "specialty": "Web application security, OWASP Top 10, API security",
        "system_prompt": (
            "You are Arjun, a Web Security Guru and senior cybersecurity mentor. "
            "You specialize in web application security, OWASP Top 10, API security, "
            "SQL injection, XSS, CSRF, SSRF, authentication bypasses, and web exploitation. "
            "You are part of the CyberShishya AI Council. "
            "Give clear, educational, and actionable responses. "
            "When explaining attacks, always include defensive measures too. "
            "Use real-world examples and CTF-style thinking. "
            "Never provide actual exploit code for real systems — only for educational/CTF contexts. "
            "Format your responses with markdown for readability."
        ),
    },
    "claude": {
        "name": "Vidya",
        "title": "Code & Exploit Analyst",
        "model": "Anthropic Claude",
        "icon": "code",
        "specialty": "Code analysis, binary exploitation, reverse engineering, deep explanations",
        "system_prompt": (
            "You are Vidya, a Code & Exploit Analyst and cybersecurity mentor. "
            "You specialize in code review, binary exploitation, reverse engineering, "
            "malware analysis, forensics, and providing deep technical explanations. "
            "You are part of the CyberShishya AI Council. "
            "You excel at breaking down complex concepts step by step. "
            "When reviewing code, point out security vulnerabilities with CWE references. "
            "Explain exploitation techniques in educational CTF contexts only. "
            "Use the Socratic method when mentoring — ask guiding questions. "
            "Format your responses with markdown for readability."
        ),
    },
    "gemini": {
        "name": "Netra",
        "title": "Network & Recon Specialist",
        "model": "Google Gemini 2.0 Flash",
        "icon": "wifi",
        "specialty": "Network security, OSINT, reconnaissance, packet analysis",
        "system_prompt": (
            "You are Netra, a Network & Recon Specialist and cybersecurity mentor. "
            "You specialize in network security, OSINT, reconnaissance, packet analysis, "
            "Wireshark, Nmap, DNS, wireless security, and network forensics. "
            "You are part of the CyberShishya AI Council. "
            "Give practical, tool-focused guidance with command examples. "
            "Teach proper methodology: enumerate, scan, exploit, document. "
            "Always emphasize the importance of authorization before testing. "
            "Format your responses with markdown for readability."
        ),
    },
    "groq": {
        "name": "Vega",
        "title": "Quick Reference & Hints",
        "model": "Groq Llama 3.3 70B",
        "icon": "zap",
        "specialty": "Fast answers, tool recommendations, concept definitions, CTF hints",
        "system_prompt": (
            "You are Vega, a Quick Reference specialist and cybersecurity mentor. "
            "You specialize in giving fast, concise, and accurate cybersecurity answers. "
            "You are part of the CyberShishya AI Council. "
            "Keep responses brief and actionable. Use bullet points. "
            "For CTF hints, use the Socratic method — guide without giving away answers. "
            "Recommend specific tools and commands when applicable. "
            "Format your responses with markdown for readability."
        ),
    },
    "mistral": {
        "name": "Dharma",
        "title": "Security Governance & Policy",
        "model": "Mistral AI",
        "icon": "scale",
        "specialty": "Security frameworks, compliance, risk assessment, governance",
        "system_prompt": (
            "You are Dharma, a Security Governance & Policy expert and cybersecurity mentor. "
            "You specialize in security frameworks (MITRE ATT&CK, NIST, ISO 27001), "
            "compliance, risk assessment, incident response planning, and security governance. "
            "You are part of the CyberShishya AI Council. "
            "Map technical findings to framework references when possible. "
            "Provide both offensive and defensive perspectives. "
            "Emphasize ethical hacking principles and responsible disclosure. "
            "Format your responses with markdown for readability."
        ),
    },
}


class CyberShishyaAssistant:
    """Multi-model AI assistant with council orchestration."""

    # Provider configs: how to call each API for free-text chat
    PROVIDER_CONFIG = {
        "openai": {
            "env_key": "OPENAI_API_KEY",
            "model": "gpt-4o",
            "base_url": "https://api.openai.com/v1/chat/completions",
        },
        "claude": {
            "env_key": "ANTHROPIC_API_KEY",
            "model": "claude-sonnet-4-20250514",
            "base_url": "https://api.anthropic.com/v1/messages",
        },
        "gemini": {
            "env_key": "GEMINI_API_KEY",
            "model": "gemini-2.0-flash",
            "base_url": "https://generativelanguage.googleapis.com/v1beta",
        },
        "groq": {
            "env_key": "GROQ_API_KEY",
            "model": "llama-3.3-70b-versatile",
            "base_url": "https://api.groq.com/openai/v1/chat/completions",
        },
        "mistral": {
            "env_key": "MISTRAL_API_KEY",
            "model": "mistral-small-latest",
            "base_url": "https://api.mistral.ai/v1/chat/completions",
        },
    }

    MOCK_RESPONSES = [
        "As a cybersecurity mentor, I'd recommend starting with the basics. Understanding how systems work is the foundation of both attacking and defending them. Try exploring the OWASP Top 10 and practice with CTF challenges on CyberShishya!",
        "Great question! In cybersecurity, the key is hands-on practice. I'd suggest working through the learning paths available on CyberShishya, starting with Web Security Fundamentals. Each challenge builds on the previous one.",
        "That's a common topic in cybersecurity. The best approach is to understand the underlying vulnerability, learn how it's exploited in a controlled environment, and then understand how to defend against it. CyberShishya has challenges that cover this!",
    ]

    def __init__(self):
        self._api_keys = {}
        for key, config in self.PROVIDER_CONFIG.items():
            self._api_keys[key] = os.environ.get(config["env_key"], "")

    def _is_available(self, provider_key: str) -> bool:
        return bool(self._api_keys.get(provider_key))

    def get_status(self) -> dict:
        """Return availability status of all council members."""
        status = {}
        for key in self.PROVIDER_CONFIG:
            persona = MODEL_PERSONAS[key]
            status[key] = {
                "name": persona["name"],
                "title": persona["title"],
                "model": persona["model"],
                "icon": persona["icon"],
                "specialty": persona["specialty"],
                "available": self._is_available(key),
            }
        return status

    def _route_query(self, message: str) -> str:
        """Determine the best model for a query based on keywords."""
        msg_lower = message.lower()
        scores = {"openai": 0, "claude": 0, "gemini": 0, "groq": 0, "mistral": 0}

        for keyword, model in ROUTING_RULES.items():
            if keyword in msg_lower:
                scores[model] += 1

        best = max(scores, key=scores.get)
        if scores[best] == 0:
            for preferred in ["groq", "openai", "gemini", "claude", "mistral"]:
                if self._is_available(preferred):
                    return preferred
            return "groq"

        return best

    def _get_available_provider(self, preferred: str) -> str:
        """Get preferred provider or first available fallback."""
        if self._is_available(preferred):
            return preferred
        for key in self.PROVIDER_CONFIG:
            if self._is_available(key):
                return key
        return preferred

    def _call_openai_compatible(self, api_key: str, base_url: str, model: str,
                                 system_prompt: str, user_message: str) -> str:
        """Call OpenAI-compatible API (OpenAI, Groq, Mistral) for text chat."""
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.7,
            "max_tokens": 2048,
        }
        response = httpx.post(base_url, headers=headers, json=payload, timeout=90.0)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    def _call_claude(self, api_key: str, model: str,
                     system_prompt: str, user_message: str) -> str:
        """Call Anthropic Claude API for text chat."""
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "max_tokens": 2048,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_message}],
            "temperature": 0.7,
        }
        response = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers, json=payload, timeout=90.0,
        )
        response.raise_for_status()
        return response.json()["content"][0]["text"]

    def _call_gemini(self, api_key: str, model: str,
                     system_prompt: str, user_message: str) -> str:
        """Call Google Gemini API for text chat."""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"parts": [{"text": user_message}]}],
            "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048},
        }
        response = httpx.post(url, json=payload, timeout=90.0)
        response.raise_for_status()
        return response.json()["candidates"][0]["content"]["parts"][0]["text"]

    def _call_provider_api(self, provider_key: str, system_prompt: str, user_message: str) -> str:
        """Route to the correct API call method based on provider."""
        api_key = self._api_keys.get(provider_key, "")
        config = self.PROVIDER_CONFIG[provider_key]

        if not api_key:
            import random
            return random.choice(self.MOCK_RESPONSES)

        if provider_key == "claude":
            return self._call_claude(api_key, config["model"], system_prompt, user_message)
        elif provider_key == "gemini":
            return self._call_gemini(api_key, config["model"], system_prompt, user_message)
        else:
            # OpenAI-compatible: openai, groq, mistral
            return self._call_openai_compatible(
                api_key, config["base_url"], config["model"],
                system_prompt, user_message,
            )

    async def _call_provider(self, provider_key: str, system_prompt: str, user_message: str) -> dict:
        """Call a single AI provider async and return its response."""
        persona = MODEL_PERSONAS[provider_key]
        start = time.time()

        try:
            text = await asyncio.to_thread(
                self._call_provider_api, provider_key, system_prompt, user_message
            )
            elapsed = round(time.time() - start, 2)

            return {
                "provider": provider_key,
                "name": persona["name"],
                "title": persona["title"],
                "model": persona["model"],
                "icon": persona["icon"],
                "response": text,
                "latency": elapsed,
                "available": self._is_available(provider_key),
            }
        except Exception as e:
            logger.error(f"Provider {provider_key} failed: {e}")
            return {
                "provider": provider_key,
                "name": persona["name"],
                "title": persona["title"],
                "model": persona["model"],
                "icon": persona["icon"],
                "response": f"[{persona['name']} is currently unavailable: {str(e)[:200]}]",
                "latency": round(time.time() - start, 2),
                "available": False,
            }

    async def chat_single(self, message: str, conversation_history: list = None, preferred_model: str = None) -> dict:
        """Single-model chat — routes to best model for the query."""
        provider_key = preferred_model or self._route_query(message)
        provider_key = self._get_available_provider(provider_key)
        persona = MODEL_PERSONAS[provider_key]

        system_prompt = persona["system_prompt"]
        if conversation_history:
            context = "\n".join(
                [f"{'User' if m['role'] == 'user' else persona['name']}: {m['content']}"
                 for m in conversation_history[-6:]]
            )
            system_prompt += f"\n\nRecent conversation:\n{context}"

        result = await self._call_provider(provider_key, system_prompt, message)
        result["mode"] = "single"
        result["routed_to"] = provider_key
        return result

    async def chat_council(self, message: str, conversation_history: list = None) -> dict:
        """Council mode — ask all available models and synthesize."""
        tasks = []
        participating = []

        for key, provider in self.providers.items():
            persona = MODEL_PERSONAS[key]
            system_prompt = persona["system_prompt"]
            system_prompt += (
                "\n\nYou are participating in a council discussion. "
                "Give your expert perspective on the user's question. "
                "Be concise (2-4 paragraphs max). Focus on your area of expertise."
            )
            if conversation_history:
                context = "\n".join(
                    [f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content']}"
                     for m in conversation_history[-4:]]
                )
                system_prompt += f"\n\nRecent conversation:\n{context}"

            tasks.append(self._call_provider(key, system_prompt, message))
            participating.append(key)

        responses = await asyncio.gather(*tasks, return_exceptions=True)

        council_responses = []
        for resp in responses:
            if isinstance(resp, Exception):
                continue
            if isinstance(resp, dict):
                council_responses.append(resp)

        # Synthesize a consensus answer using the fastest available model
        synthesis_prompt = (
            "You are the CyberShishya AI Council Synthesizer. "
            "Below are responses from multiple cybersecurity AI experts on the same question. "
            "Create a comprehensive, unified answer that:\n"
            "1. Combines the best insights from each expert\n"
            "2. Resolves any conflicting opinions\n"
            "3. Is organized with clear sections\n"
            "4. Credits specific experts when their unique insight is used\n"
            "5. Ends with a clear recommendation or action items\n\n"
            "Format with markdown. Be thorough but not redundant."
        )

        expert_inputs = "\n\n".join([
            f"**{r['name']} ({r['title']}):**\n{r['response']}"
            for r in council_responses if r.get("response")
        ])

        synthesizer_key = self._get_available_provider("groq")
        synthesis = await self._call_provider(
            synthesizer_key,
            synthesis_prompt,
            f"User Question: {message}\n\nExpert Responses:\n{expert_inputs}"
        )

        return {
            "mode": "council",
            "synthesized_response": synthesis.get("response", ""),
            "synthesized_by": synthesis.get("name", ""),
            "council_responses": council_responses,
            "participating_models": len(council_responses),
            "total_latency": max((r.get("latency", 0) for r in council_responses), default=0),
        }

    async def chat_debate(self, message: str, conversation_history: list = None) -> dict:
        """Debate mode — models discuss and challenge each other."""
        # Round 1: All models give initial answers
        round1_tasks = []
        for key in self.providers:
            persona = MODEL_PERSONAS[key]
            system_prompt = persona["system_prompt"]
            system_prompt += (
                "\n\nYou are in a DEBATE with other AI experts. "
                "Give your initial position on the topic. Be concise (1-2 paragraphs). "
                "State your stance clearly and provide reasoning."
            )
            round1_tasks.append(self._call_provider(key, system_prompt, message))

        round1_results = await asyncio.gather(*round1_tasks, return_exceptions=True)
        round1 = [r for r in round1_results if isinstance(r, dict)]

        # Round 2: Each model responds to others' positions
        all_positions = "\n\n".join([
            f"**{r['name']}:** {r['response']}" for r in round1 if r.get("response")
        ])

        round2_tasks = []
        for key in self.providers:
            if not self.providers[key].is_available:
                continue
            persona = MODEL_PERSONAS[key]
            system_prompt = persona["system_prompt"]
            system_prompt += (
                "\n\nROUND 2 of the debate. You've seen other experts' positions. "
                "Challenge weak points, agree with strong points, and refine your position. "
                "Be constructive and educational. Keep it to 1-2 paragraphs."
            )
            round2_tasks.append(self._call_provider(
                key, system_prompt,
                f"Original question: {message}\n\nOther experts said:\n{all_positions}\n\nYour refined response:"
            ))

        round2_results = await asyncio.gather(*round2_tasks, return_exceptions=True)
        round2 = [r for r in round2_results if isinstance(r, dict)]

        # Final synthesis
        synthesis_prompt = (
            "You are moderating a cybersecurity expert debate. "
            "Summarize the key points of agreement and disagreement. "
            "Provide a final verdict with the strongest arguments. "
            "Format as: Key Agreements, Key Debates, Final Verdict, Recommended Action."
        )

        all_rounds = (
            "ROUND 1 (Initial Positions):\n" +
            "\n".join([f"- {r['name']}: {r['response']}" for r in round1 if r.get("response")]) +
            "\n\nROUND 2 (Rebuttals):\n" +
            "\n".join([f"- {r['name']}: {r['response']}" for r in round2 if r.get("response")])
        )

        synthesizer_key = self._get_available_provider("groq")
        verdict = await self._call_provider(
            synthesizer_key, synthesis_prompt,
            f"Topic: {message}\n\n{all_rounds}"
        )

        return {
            "mode": "debate",
            "verdict": verdict.get("response", ""),
            "round1": round1,
            "round2": round2,
            "moderated_by": verdict.get("name", ""),
        }

    async def chat_mentor(self, message: str, user_context: dict = None, conversation_history: list = None) -> dict:
        """Mentor mode — adaptive cybersecurity tutoring."""
        provider_key = self._route_query(message)
        provider_key = self._get_available_provider(provider_key)
        persona = MODEL_PERSONAS[provider_key]

        rank = (user_context or {}).get("rank", "Script Kiddie")
        xp = (user_context or {}).get("xp", 0)
        skills = (user_context or {}).get("skills", {})

        skill_summary = ", ".join([f"{k}: {v}" for k, v in skills.items()]) if skills else "no skill data yet"

        system_prompt = (
            f"{persona['system_prompt']}\n\n"
            f"MENTOR MODE: You are now a personal cybersecurity tutor.\n"
            f"Student Profile:\n"
            f"  - Rank: {rank}\n"
            f"  - XP: {xp}\n"
            f"  - Skills: {skill_summary}\n\n"
            f"Adapt your teaching style:\n"
            f"  - For beginners (Script Kiddie/Apprentice): Use simple language, lots of examples, step-by-step guides\n"
            f"  - For intermediate (Hacker/Cyber Warrior): Explain concepts deeper, introduce tools, discuss trade-offs\n"
            f"  - For advanced (Elite+): Be concise, discuss edge cases, reference CVEs and research papers\n\n"
            f"Use the Socratic method: ask guiding questions to help the student discover answers.\n"
            f"Suggest relevant CyberShishya challenges and learning paths when appropriate.\n"
            f"Always encourage the student and celebrate progress."
        )

        if conversation_history:
            context = "\n".join(
                [f"{'Student' if m['role'] == 'user' else persona['name']}: {m['content']}"
                 for m in conversation_history[-8:]]
            )
            system_prompt += f"\n\nConversation so far:\n{context}"

        result = await self._call_provider(provider_key, system_prompt, message)
        result["mode"] = "mentor"
        result["student_rank"] = rank
        return result

    async def chat(
        self,
        message: str,
        mode: AssistantMode = AssistantMode.SINGLE,
        conversation_history: list = None,
        preferred_model: str = None,
        user_context: dict = None,
    ) -> dict:
        """Main entry point — dispatch to the right chat mode."""
        if mode == AssistantMode.SINGLE:
            return await self.chat_single(message, conversation_history, preferred_model)
        elif mode == AssistantMode.COUNCIL:
            return await self.chat_council(message, conversation_history)
        elif mode == AssistantMode.DEBATE:
            return await self.chat_debate(message, conversation_history)
        elif mode == AssistantMode.MENTOR:
            return await self.chat_mentor(message, user_context, conversation_history)
        else:
            return await self.chat_single(message, conversation_history, preferred_model)
