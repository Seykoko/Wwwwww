"""Free/community AI providers used by the Universal AI Video Agent.

These endpoints are community-hosted Hugging Face Spaces. They may sleep,
queue, change, or exhaust shared ZeroGPU quotas. No paid inference API is used.
"""
from __future__ import annotations

import os
from functools import lru_cache

from gradio_client import Client


@lru_cache(maxsize=4)
def _client(space_id: str) -> Client:
    return Client(space_id, verbose=False)


def generate_text(prompt: str, system: str, max_tokens: int = 1200) -> str:
    """Generate text with a public community Space; no HF token is required."""
    space_id = os.getenv("COMMUNITY_TEXT_SPACE", "specimba/nexus-os-lab")
    model_id = os.getenv("COMMUNITY_TEXT_MODEL", "qwen2.5-0.5b")
    client = _client(space_id)
    result = client.predict(
        model_id,
        prompt,
        system,
        0.65,
        0.9,
        max_tokens,
        api_name="/generate",
    )
    if isinstance(result, (list, tuple)):
        result = result[0] if result else ""
    text = str(result).strip()
    if not text:
        raise RuntimeError("Community text model returned an empty response.")
    return text
