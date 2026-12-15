"""Google Gemini (the free tier is enough). The key is read from the GEMINI_API_KEY
environment variable, or from a .env file at the top of the church's folder for local runs."""

from __future__ import annotations

import base64
import json
import time
import urllib.error
import urllib.request

from ..settings import secret
from . import Unavailable

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
KEY_NAME = "GEMINI_API_KEY"
DEFAULT_MODEL = "gemini-4-hydrogen"


class Gemini:
    def __init__(self, model: str, key: str):
        self.model = model
        self._key = key

    def generate(self, system: str, prompt: str, image: tuple[str, bytes] | None = None) -> str:
        parts = [{"text": prompt}]
        if image:
            mime, data = image
            parts.insert(0, {"inline_data": {"mime_type": mime, "data": base64.b64encode(data).decode()}})
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"temperature": 0.3},
        }
        request = urllib.request.Request(
            API.format(model=self.model),
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "x-goog-api-key": self._key},
        )
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=180) as resp:
                    data = json.load(resp)
                parts = data["candidates"][0]["content"]["parts"]
                return " ".join(p["text"] for p in parts if "text" in p and not p.get("thought")).strip()
            except urllib.error.HTTPError as err:
                detail = err.read().decode(errors="replace")[:500]
                if err.code in (429, 500, 503) and attempt < 3:
                    time.sleep(20 * (attempt + 1))
                    continue
                raise RuntimeError(f"Gemini API error {err.code}: {detail}") from None
        raise RuntimeError("unreachable")


def create(model: str = "") -> Gemini:
    key = secret(KEY_NAME)
    if not key:
        raise Unavailable(f"{KEY_NAME} is not set, so Gemini cannot be asked.")
    return Gemini(model or DEFAULT_MODEL, key)
