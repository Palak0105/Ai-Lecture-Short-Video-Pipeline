from __future__ import annotations

import json
import logging
import os
import re
import subprocess
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class VideoInfo:
    duration_s: float
    width: int
    height: int


def _run(cmd: list[str]) -> None:
    logger.info("ffmpeg cmd: %s", " ".join(cmd))
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "ffmpeg failed")


def probe(ffprobe_bin: str, input_path: str, *, ffmpeg_bin: str | None = None) -> VideoInfo:
    try:
        cmd = [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-show_entries",
            "stream=width,height",
            "-select_streams",
            "v:0",
            "-of",
            "json",
            input_path,
        ]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if proc.returncode == 0:
            data = json.loads(proc.stdout)
            duration_s = float(data["format"]["duration"])
            stream = data["streams"][0]
            return VideoInfo(duration_s=duration_s, width=int(stream["width"]), height=int(stream["height"]))
        logger.warning("ffprobe failed, falling back to ffmpeg parse: %s", proc.stderr.strip())
    except FileNotFoundError:
        logger.warning("ffprobe not found, falling back to ffmpeg parse")

    if not ffmpeg_bin:
        raise RuntimeError("ffprobe unavailable and ffmpeg fallback not provided.")
    return _probe_with_ffmpeg(ffmpeg_bin, input_path)


def _probe_with_ffmpeg(ffmpeg_bin: str, input_path: str) -> VideoInfo:
    # ffmpeg prints media metadata to stderr.
    cmd = [ffmpeg_bin, "-i", input_path, "-f", "null", "-"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    text = proc.stderr or ""
    if proc.returncode != 0 and "Duration:" not in text:
        raise RuntimeError(text.strip() or "ffmpeg probe failed")

    dur_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", text)
    if not dur_match:
        raise RuntimeError("Could not parse duration from ffmpeg output.")
    hh, mm, ss = dur_match.groups()
    duration_s = int(hh) * 3600 + int(mm) * 60 + float(ss)

    # Try to parse first video stream resolution "... 1920x1080 ..."
    wh_match = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", text)
    if wh_match:
        width, height = int(wh_match.group(1)), int(wh_match.group(2))
    else:
        width, height = 1280, 720

    return VideoInfo(duration_s=duration_s, width=width, height=height)


def cut_segment(
    ffmpeg_bin: str,
    input_path: str,
    *,
    start_s: float,
    end_s: float,
    output_path: str,
) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    duration = max(0.1, end_s - start_s)
    cmd = [
        ffmpeg_bin,
        "-y",
        "-ss",
        str(start_s),
        "-i",
        input_path,
        "-t",
        str(duration),
        "-c",
        "copy",
        output_path,
    ]
    _run(cmd)


def render_horizontal_16_9(
    ffmpeg_bin: str,
    input_path: str,
    *,
    output_path: str,
    width: int = 1280,
    height: int = 720,
) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    # Fit inside 16:9, letterbox if needed.
    vf = (
        f"scale=w={width}:h={height}:force_original_aspect_ratio=decrease,"
        f"pad=w={width}:h={height}:x=(ow-iw)/2:y=(oh-ih)/2:color=black"
    )
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        input_path,
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        output_path,
    ]
    _run(cmd)


def render_vertical_9_16(
    ffmpeg_bin: str,
    input_path: str,
    *,
    output_path: str,
    width: int = 1080,
    height: int = 1920,
) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    # Center-crop to 9:16 then scale.
    # Crop size computed from input height: crop_w = h*9/16, crop_h = h
    vf = (
        "crop=w=ih*9/16:h=ih:x=(iw-ih*9/16)/2:y=0,"
        f"scale=w={width}:h={height}"
    )
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        input_path,
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        output_path,
    ]
    _run(cmd)


def extract_thumbnail(
    ffmpeg_bin: str,
    input_path: str,
    *,
    at_s: float,
    output_path: str,
) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cmd = [
        ffmpeg_bin,
        "-y",
        "-ss",
        str(at_s),
        "-i",
        input_path,
        "-frames:v",
        "1",
        "-q:v",
        "3",
        output_path,
    ]
    _run(cmd)


def burn_subtitles(
    ffmpeg_bin: str,
    input_path: str,
    *,
    vtt_path: str,
    output_path: str,
) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    # Basic styling; works well for Shorts/Reels.
    style = (
        "FontName=Arial,FontSize=22,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,"
        "Alignment=2,MarginV=40"
    )
    vf = f"subtitles='{vtt_path}':force_style='{style}'"
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        input_path,
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        output_path,
    ]
    _run(cmd)

