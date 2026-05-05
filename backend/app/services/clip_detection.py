from __future__ import annotations

import logging
import math

from app.domain.models import ClipPlan
from app.services.groq_client import GroqClient
from app.services.timecode import seconds_to_mmss

logger = logging.getLogger(__name__)


CLIPS_SCHEMA_HINT = """
[
  {"start":"mm:ss","end":"mm:ss","title":"string","description":"string","score":0.0}
]
""".strip()


def detect_clips(
    *,
    transcript_text: str,
    duration_s: float,
    groq: GroqClient | None,
    target_count: int = 4,
) -> list[ClipPlan]:
    """
    Returns 3–5 clip candidates in mm:ss. If Groq is unavailable, falls back
    to a deterministic heuristic so the pipeline still works locally.
    """
    if groq is None:
        logger.warning("Groq not configured; using heuristic clip selection.")
        return _heuristic_clips(duration_s=duration_s, target_count=target_count)

    system = "You are an expert short-form video editor."
    user = f"""
Given this transcript from a lecture, pick {target_count} high-quality short clips.
Constraints:
- Return 3 to 5 items.
- Each clip should be 45s to 90s.
- Prefer hooks, clear explanations, punchy takeaways.
- Include a concise 1-2 sentence description for each clip.
- Timecodes MUST be within the video duration and in mm:ss.
- Ensure start < end.

VIDEO_DURATION_SECONDS={duration_s}

TRANSCRIPT:
{transcript_text[:12000]}
""".strip()

    try:
        raw = groq.chat_json(system=system, user=user, json_schema_hint=CLIPS_SCHEMA_HINT)
    except Exception as e:
        logger.warning("Groq clip detection failed; using heuristic clips: %s", e)
        return _heuristic_clips(duration_s=duration_s, target_count=target_count)
    if not isinstance(raw, list):
        raise ValueError("Clip detection JSON must be a list.")

    plans: list[ClipPlan] = []
    for item in raw:
        try:
            if isinstance(item, dict):
                plans.append(ClipPlan.from_dict(item))
        except Exception as e:
            logger.warning("Skipping invalid clip item %s (%s)", item, e)

    plans = _sanitize(plans, duration_s=duration_s)
    if len(plans) < 3:
        logger.warning("Too few valid clips from Groq; padding with heuristic.")
        plans = (plans + _heuristic_clips(duration_s=duration_s, target_count=3))[:3]
    return plans[:5]


def _sanitize(plans: list[ClipPlan], *, duration_s: float) -> list[ClipPlan]:
    from app.services.timecode import mmss_to_seconds

    out: list[ClipPlan] = []
    for p in plans:
        try:
            s = mmss_to_seconds(p.start)
            e = mmss_to_seconds(p.end)
        except Exception:
            continue
        if s < 0 or e <= s:
            continue
        if s > duration_s:
            continue
        e = min(e, duration_s)
        if e - s < 15:
            continue
        score = p.score
        if score is None:
            score = 0.6
        score = float(max(0.0, min(1.0, score)))
        description = (p.description or "").strip()
        if not description:
            description = f"Short highlight from {p.start} to {p.end}."
        out.append(
            ClipPlan(
                start=seconds_to_mmss(s),
                end=seconds_to_mmss(e),
                title=p.title,
                description=description,
                score=score,
            )
        )

    # sort by score desc, then earlier start
    def key(x: ClipPlan):
        s = mmss_to_seconds(x.start)
        return (-float(x.score or 0.0), s)

    return sorted(out, key=key)


def _heuristic_clips(*, duration_s: float, target_count: int) -> list[ClipPlan]:
    # Sample evenly across the middle 80% of the video.
    n = max(3, min(5, target_count))
    start_min = duration_s * 0.1
    start_max = duration_s * 0.85
    if start_max <= start_min:
        start_min, start_max = 0.0, max(1.0, duration_s - 60.0)
    step = (start_max - start_min) / max(1, n)
    clip_len = min(75.0, max(45.0, duration_s / 20.0))

    plans: list[ClipPlan] = []
    for i in range(n):
        s = start_min + step * i
        e = min(duration_s, s + clip_len)
        score = 0.55 + 0.1 * math.sin(i)
        plans.append(
            ClipPlan(
                start=seconds_to_mmss(s),
                end=seconds_to_mmss(e),
                title=f"Key Moment #{i+1}",
                description=f"A concise takeaway clip covering key point #{i+1}.",
                score=float(max(0.0, min(1.0, score))),
            )
        )
    return plans

