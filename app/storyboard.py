import json
import os
import re
from app.community_providers import generate_text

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
    scene_count = max(3, min(12, round(duration_seconds / 8)))
    system = (
        "You are a professional video writer and storyboard artist. "
        "Return only valid JSON, no markdown. Keep all scenes visually coherent. "
        "Do not claim to create media files. The total scene durations must equal the requested duration."
    )
    user = {
        "task": "Create a production-ready video story and scene storyboard.",
        "topic": topic,
        "duration_seconds": duration_seconds,
        "language": language,
        "visual_style": style,
        "aspect_ratio": aspect_ratio,
        "requirements": {
            "scene_count": scene_count,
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
    prompt = (
        "Create a storyboard for this video. Return only a valid JSON object. "
        "Do not include markdown fences.\n\n"
        + json.dumps(user, ensure_ascii=False)
    )
    raw = generate_text(prompt, system, max_tokens=min(2048, 256 + scene_count * 180))
    result = _extract_json(raw)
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
