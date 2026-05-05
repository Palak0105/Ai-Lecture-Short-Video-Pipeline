from __future__ import annotations

import logging
import subprocess
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TranscriptSegment:
    start_s: float
    end_s: float
    text: str


@dataclass(frozen=True)
class Transcript:
    text: str
    segments: list[TranscriptSegment]


def transcribe(*, input_path: str, settings) -> Transcript:
    provider = (settings.whisper_provider or "mock").lower()
    if provider != "mock":
        logger.warning("Unsupported WHISPER_PROVIDER=%s. Falling back to mock.", provider)
    return transcribe_mock(input_path=input_path, ffprobe_bin=settings.ffprobe_bin)


def transcribe_mock(*, input_path: str, ffprobe_bin: str) -> Transcript:
    """
    Fast local fallback that keeps the pipeline working without heavy deps.
    """
    duration_s = _probe_duration(ffprobe_bin=ffprobe_bin, input_path=input_path)
    text = f"Mock transcript generated locally. Detected duration ~{int(duration_s)}s."
    seg = TranscriptSegment(start_s=0.0, end_s=min(duration_s, 30.0), text=text)
    return Transcript(text=text, segments=[seg])


def _probe_duration(*, ffprobe_bin: str, input_path: str) -> float:
    cmd = [
        ffprobe_bin,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        input_path,
    ]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except FileNotFoundError:
        logger.warning("ffprobe not found while probing duration; returning 0.")
        return 0.0
    if proc.returncode != 0:
        logger.warning("ffprobe duration failed: %s", proc.stderr.strip())
        return 0.0
    try:
        return float(proc.stdout.strip())
    except Exception:
        return 0.0

