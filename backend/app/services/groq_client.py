from __future__ import annotations

import json
import logging
from dataclasses import dataclass

import requests

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GroqClient:
    api_key: str
    model: str

    def chat_json(self, *, system: str, user: str, json_schema_hint: str) -> dict:
        """
        Uses Groq chat completions API and parses strict JSON.
        """
        url = "https://api.groq.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": self.model,
            "temperature": 0.2,
            "messages": [
                {
                    "role": "system",
                    "content": system
                    + "\n\nReturn ONLY valid JSON. No markdown. No extra keys.\n"
                    + f"Schema:\n{json_schema_hint}",
                },
                {"role": "user", "content": user},
            ],
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=120)
        if resp.status_code >= 400:
            raise RuntimeError(f"Groq error {resp.status_code}: {resp.text}")
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        return _extract_json_object_or_array(content)

    def ping(self) -> None:
        """
        Lightweight connectivity check.
        """
        _ = self.chat_json(
            system="Return ONLY valid JSON.",
            user="Return {\"ok\":true}.",
            json_schema_hint='{"ok":true}',
        )


def _extract_json_object_or_array(text: str) -> dict:
    t = (text or "").strip()
    # Fast path.
    try:
        parsed = json.loads(t)
        if isinstance(parsed, (dict, list)):
            return parsed  # type: ignore[return-value]
    except Exception:
        pass

    # Attempt to extract first JSON object/array by scanning braces.
    start_candidates = [i for i, ch in enumerate(t) if ch in "{["]
    for start in start_candidates[:5]:
        for end in range(len(t), start + 1, -1):
            chunk = t[start:end].strip()
            if not chunk or chunk[0] not in "{[" or chunk[-1] not in "}]":
                continue
            try:
                parsed = json.loads(chunk)
                if isinstance(parsed, (dict, list)):
                    return parsed  # type: ignore[return-value]
            except Exception:
                continue

    raise ValueError("Model did not return valid JSON.")

