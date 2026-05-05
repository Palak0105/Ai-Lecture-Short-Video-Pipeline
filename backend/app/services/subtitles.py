from __future__ import annotations

from app.services.transcription import TranscriptSegment


def make_vtt_for_range(segments: list[TranscriptSegment], *, start_s: float, end_s: float) -> str:
    """
    Create a simple WebVTT string for a clip time range.
    We rebase timestamps to 0 for clip playback.
    """

    def fmt(ts: float) -> str:
        if ts < 0:
            ts = 0
        hh = int(ts // 3600)
        mm = int((ts % 3600) // 60)
        ss = int(ts % 60)
        ms = int(round((ts - int(ts)) * 1000))
        return f"{hh:02d}:{mm:02d}:{ss:02d}.{ms:03d}"

    lines: list[str] = ["WEBVTT", ""]
    idx = 1
    for seg in segments:
        if seg.end_s <= start_s or seg.start_s >= end_s:
            continue
        s = max(seg.start_s, start_s) - start_s
        e = min(seg.end_s, end_s) - start_s
        text = (seg.text or "").strip()
        if not text:
            continue
        lines.append(str(idx))
        lines.append(f"{fmt(s)} --> {fmt(e)}")
        lines.append(text)
        lines.append("")
        idx += 1
    return "\n".join(lines).strip() + "\n"

