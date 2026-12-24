"""Free AI text generation through the public AI Horde OpenAI-compatible API.

Anonymous access is supported with the public key. Requests may wait in a
community queue and can fail when no compatible volunteer worker is online.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


def generate_text(prompt: str, system: str, max_tokens: int = 1200) -> str:
    base_url = os.getenv("AI_HORDE_BASE_URL", "https://oai.aihorde.net/v1").rstrip("/")
    api_key = os.getenv("AI_HORDE_API_KEY", "0000000000")
    model = os.getenv("AI_HORDE_TEXT_MODEL", "koboldcpp/Qwen3-Coder-Next")

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.3,
        "top_p": 0.9,
        "max_tokens": min(max(128, int(max_tokens)), 1024),
    }
    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Universal-AI-Video-Agent/0.4",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=240) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1000]
        raise RuntimeError(f"AI Horde HTTP {exc.code}: {detail}") from exc
    except Exception as exc:
        raise RuntimeError(f"AI Horde request failed: {exc}") from exc

    try:
        text = result["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        raise RuntimeError(f"AI Horde returned an unexpected response: {result}") from exc

    if not text:
        raise RuntimeError("AI Horde returned an empty response.")
    return text
