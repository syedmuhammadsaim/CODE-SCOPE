"""
Optional Groq AI Project Reviewer for CODE-SCOPE.
Generates a concise executive architecture summary, strengths, and recommendations
when GROQ_API_KEY is configured in the environment or .env file.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import requests

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"


def load_local_env(env_path: Path) -> None:
    """Load key=value pairs from a local .env file without overriding existing env vars."""
    if not env_path.is_file():
        return
    try:
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ and val:
                os.environ[key] = val
    except OSError:
        pass


def generate_ai_summary(report: dict[str, Any], readme_excerpt: str = "") -> dict[str, Any]:
    """Call Groq Llama-3 to generate a real AI architecture review from scan metrics."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return {
            "enabled": False,
            "model": GROQ_MODEL,
            "summary": "",
            "strengths": [],
            "improvements": [],
            "note": "Add GROQ_API_KEY to .env (or cloud environment variables) to unlock live Groq AI architecture reviews.",
        }

    s = report.get("summary", {})
    langs = [f"{l['language']} ({l['percent']}%)" for l in report.get("languages", []) if l.get("is_code")][:6]
    fws = [fw["name"] for fw in report.get("frameworks", [])][:12]
    health = report.get("health", {})

    prompt = (
        "You are a Senior Principal Software Architect. Analyze these static-scan metrics of a software project "
        "and return ONLY valid JSON with keys: "
        '"summary" (2-3 concise sentences explaining what the project is and its architecture), '
        '"strengths" (array of 3 concise bullet strings), and '
        '"improvements" (array of 3 concise actionable engineering recommendations).\n\n'
        f"Project Name: {report.get('project_name')}\n"
        f"Type: {report.get('project_type')}\n"
        f"Primary Language: {s.get('primary_language')}\n"
        f"Languages: {', '.join(langs) or 'N/A'}\n"
        f"Frameworks/Tools: {', '.join(fws) or 'None detected'}\n"
        f"Folders: {s.get('total_folders')}, Code Files: {s.get('code_files')}, Code Lines: {s.get('code_lines')}\n"
        f"API Endpoints Detected: {s.get('api_endpoints')}, DB Models Detected: {s.get('db_models')}\n"
        f"Tests: {health.get('has_tests')}, CI/CD: {health.get('has_ci')}, Secrets Found: {health.get('secrets_count')}\n"
        f"Quality Score: {report.get('quality', {}).get('score')}/100\n"
        f"README Excerpt:\n{readme_excerpt[:1200]}"
    )

    try:
        resp = requests.post(
            GROQ_API_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": GROQ_MODEL,
                "temperature": 0.25,
                "max_tokens": 500,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": "Respond strictly with valid JSON."},
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=20,
        )
        if resp.status_code != 200:
            return {
                "enabled": False,
                "model": GROQ_MODEL,
                "summary": "",
                "strengths": [],
                "improvements": [],
                "note": f"Groq API returned HTTP {resp.status_code}. Check your GROQ_API_KEY.",
            }

        content = resp.json()["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        return {
            "enabled": True,
            "model": GROQ_MODEL,
            "summary": str(parsed.get("summary") or "").strip(),
            "strengths": [str(x) for x in (parsed.get("strengths") or [])][:4],
            "improvements": [str(x) for x in (parsed.get("improvements") or [])][:4],
            "note": "",
        }
    except Exception as exc:
        return {
            "enabled": False,
            "model": GROQ_MODEL,
            "summary": "",
            "strengths": [],
            "improvements": [],
            "note": f"Groq AI summary unavailable: {exc}",
        }
