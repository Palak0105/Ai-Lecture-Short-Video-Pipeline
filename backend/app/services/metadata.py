from __future__ import annotations

import logging

from app.domain.models import Metadata
from app.services.groq_client import GroqClient

logger = logging.getLogger(__name__)


META_SCHEMA_HINT = """
{"video_title":"string","description":"string","hashtags":["#tag1","#tag2"]}
""".strip()


def generate_metadata(*, transcript_text: str, clip_titles: list[str], groq: GroqClient | None) -> Metadata:
    if groq is None:
        logger.warning("Groq not configured; using fallback metadata.")
        base = (clip_titles[0] if clip_titles else "Lecture Highlights").strip() or "Lecture Highlights"
        return Metadata(
            video_title=base,
            description="Auto-generated short clips from the uploaded lecture video.",
            hashtags=["#learning", "#education", "#shorts", "#reels"],
        )

    system = "You are a social video copywriter."
    user = f"""
Write metadata for a set of short clips extracted from a lecture.
Rules:
- Keep title under 70 characters.
- Description 1-3 short paragraphs, include a CTA.
- Hashtags: 8-15, each starting with #, no spaces.

CLIP_TITLES:
{clip_titles}

TRANSCRIPT (truncated):
{transcript_text[:8000]}
""".strip()

    try:
        raw = groq.chat_json(system=system, user=user, json_schema_hint=META_SCHEMA_HINT)
        if not isinstance(raw, dict):
            raise ValueError("Metadata JSON must be an object.")
        m = Metadata.from_dict(raw)
    except Exception as e:
        logger.warning("Groq metadata generation failed; using fallback metadata: %s", e)
        base = (clip_titles[0] if clip_titles else "Lecture Highlights").strip() or "Lecture Highlights"
        return Metadata(
            video_title=base,
            description="Auto-generated short clips from the uploaded lecture video.",
            hashtags=["#learning", "#education", "#shorts", "#reels"],
        )
    hashtags = []
    for h in m.hashtags:
        hh = h.strip()
        if not hh:
            continue
        if not hh.startswith("#"):
            hh = "#" + hh.replace(" ", "")
        hashtags.append(hh)
    return Metadata(video_title=m.video_title.strip(), description=m.description.strip(), hashtags=hashtags[:20])

