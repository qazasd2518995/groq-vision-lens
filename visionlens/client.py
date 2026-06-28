"""Groq vision chat client (OpenAI-compatible multimodal messages)."""
from __future__ import annotations

import json
import os
import time

import requests

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
VISION_MODEL = os.getenv("VISION_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")


class VisionError(RuntimeError):
    pass


def _api_key() -> str:
    key = os.getenv("GROQ_API_KEY", "")
    if not key:
        raise RuntimeError("GROQ_API_KEY is not set. Copy .env.example to .env and add your key.")
    return key


def vision_chat(
    text: str,
    image_data_url: str,
    *,
    json_mode: bool = False,
    max_tokens: int = 1024,
    max_retries: int = 3,
) -> str:
    """Send one text+image turn to the vision model and return the reply text."""
    content = [
        {"type": "text", "text": text},
        {"type": "image_url", "image_url": {"url": image_data_url}},
    ]
    payload: dict = {
        "model": VISION_MODEL,
        "messages": [{"role": "user", "content": content}],
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    headers = {"Authorization": f"Bearer {_api_key()}", "Content-Type": "application/json"}
    url = f"{GROQ_BASE_URL}/chat/completions"

    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=90)
            if resp.status_code in (429, 500, 502, 503):
                raise VisionError(f"transient {resp.status_code}")
            if resp.status_code == 400:
                raise VisionError(f"bad request: {resp.text[:200]}")
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
        except (requests.RequestException, VisionError) as exc:
            last_err = exc
            # don't retry deterministic 400s
            if "bad request" in str(exc) or attempt == max_retries - 1:
                break
            time.sleep(2**attempt)
    raise VisionError(f"Vision request failed: {last_err}")


def parse_json(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError as exc:
        raise VisionError(f"Model did not return valid JSON: {content[:120]}") from exc
