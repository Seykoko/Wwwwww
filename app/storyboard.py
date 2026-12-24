import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^\`\`\`(?:json)?\s*", "", text)
        text = re.sub(r"\s*\`\`\`$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("The language model did not return a JSON object.")
    return json.loads(text[start:end + 1])

def create_storyboard(topic: str, duration_seconds: int, language: str, style: str, aspect_ratio: str) -> dict:
    base_url = os.getenv("LLM_BASE_URL", "").strip().rstrip("/")
    api_key = (os.getenv("HF_TOKEN", "") or os.getenv("LLM_API_KEY", "")).strip()
    model = os.getenv("LLM_MODEL", "deepseek-ai/DeepSeek-V3.2:cheapest").strip()
    if not base_url or not api_key or not model:
        raise RuntimeError("Hugging Face Inference is not configured. Set HF_TOKEN with Make calls to Inference Providers permission. You may also set LLM_MODEL to another supported model.")
    url = base_url if base_url.endswith("/chat/completions") else base_url + "/chat/completions"
    system = (
        "You are a professional video writer and storyboard artist. "
        "Return only valid JSON, no markdown. Keep all scenes visually coherent. "
        "Do not claim to create images, video, audio or files."
    )
    user = {
        "task": "Create a production-ready video story and scene storyboard.",
        "topic": topic,
        "duration_seconds": duration_seconds,
        "language": language,
        "visual_style": style,
        "aspect_ratio": aspect_ratio,
        "requirements": {
            "scene_count": max(3, min(12, round(duration_seconds / 8))),
            "scene_fields": ["scene_number", "duration_seconds", "visual_prompt", "narration", "camera", "sound_effects"],
            "total_scene_duration_must_equal_video_duration": True,
            "visual_prompts_must_be_specific_and_consistent": True,
            "narration_language": language
        },
        "json_schema": {
            "title": "string",
            "logline": "string",
            "narration": "string",
            "scenes": [{
                "scene_number": "integer",
                "duration_seconds": "integer",
                "visual_prompt": "string",
                "narration": "string",
                "camera": "string",
                "sound_effects": ["string"]
            }]
        }
    }
    payload = json.dumps({
        "model": model,
        "temperature": 0.7,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(user, ensure_ascii=False)}
        ]
    }).encode("utf-8")
    request = Request(url, data=payload, headers={
        "Authorization": "Bearer " + api_key,
        "Content-Type": "application/json"
    }, method="POST")
    try:
        with urlopen(request, timeout=90) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1000]
        raise RuntimeError(f"LLM provider returned HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"Could not reach LLM provider: {exc}") from exc
    try:
        content = data["choices"][0]["message"]["content"]
        result = _extract_json(content)
    except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"LLM response could not be parsed as storyboard JSON: {exc}") from exc
    scenes = result.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise RuntimeError("LLM returned no scenes.")
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict) or not scene.get("visual_prompt"):
            raise RuntimeError(f"Scene {index} is missing a visual_prompt.")
        scene["scene_number"] = index
        scene["duration_seconds"] = max(1, int(scene.get("duration_seconds", 1)))
        scene.setdefault("narration", "")
        scene.setdefault("camera", "")
        scene.setdefault("sound_effects", [])
    total = sum(scene["duration_seconds"] for scene in scenes)
    if total != duration_seconds:
        # Normalize scene durations while preserving a minimum of one second.
        remaining = duration_seconds
        for index, scene in enumerate(scenes):
            left = len(scenes) - index
            allocated = max(1, round(duration_seconds * scene["duration_seconds"] / total))
            scene["duration_seconds"] = min(allocated, remaining - (left - 1))
            remaining -= scene["duration_seconds"]
    result["scenes"] = scenes
    result.setdefault("title", topic)
    result.setdefault("logline", "")
    result.setdefault("narration", " ".join(s.get("narration", "") for s in scenes))
    return result
