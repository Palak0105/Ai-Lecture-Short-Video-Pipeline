from __future__ import annotations

import os
import shutil
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    secret_key: str
    frontend_origins: list[str]
    upload_dir: str
    output_dir: str

    whisper_provider: str

    groq_api_key: str | None
    groq_model: str

    ffmpeg_bin: str
    ffprobe_bin: str

    enable_subtitles: bool

    @staticmethod
    def from_env() -> "Settings":
        load_dotenv()
        base_dir = os.path.abspath(os.getcwd())

        def getenv(name: str, default: str | None = None) -> str | None:
            v = os.getenv(name)
            return v if v is not None and v != "" else default

        def getbool(name: str, default: bool) -> bool:
            v = os.getenv(name)
            if v is None:
                return default
            return v.strip().lower() in {"1", "true", "yes", "y", "on"}

        origins_raw = getenv("FRONTEND_ORIGIN", "http://localhost:5173") or "http://localhost:5173"
        # Allow comma-separated origins; include both localhost and 127.0.0.1 for dev UX.
        origins = [o.strip() for o in origins_raw.split(",") if o.strip()]
        if "http://localhost:5173" not in origins:
            origins.append("http://localhost:5173")
        if "http://127.0.0.1:5173" not in origins:
            origins.append("http://127.0.0.1:5173")

        upload_dir = getenv("UPLOAD_DIR", "uploads") or "uploads"
        output_dir = getenv("OUTPUT_DIR", "outputs") or "outputs"
        if not os.path.isabs(upload_dir):
            upload_dir = os.path.join(base_dir, upload_dir)
        if not os.path.isabs(output_dir):
            output_dir = os.path.join(base_dir, output_dir)

        ffmpeg_bin = _resolve_binary(
            preferred=getenv("FFMPEG_BIN", "ffmpeg") or "ffmpeg",
            fallback_candidates=[
                "/opt/homebrew/bin/ffmpeg",
                "/usr/local/bin/ffmpeg",
                "ffmpeg",
            ],
            allow_imageio_ffmpeg=True,
        )
        ffprobe_bin = _resolve_binary(
            preferred=getenv("FFPROBE_BIN", "ffprobe") or "ffprobe",
            fallback_candidates=[
                "/opt/homebrew/bin/ffprobe",
                "/usr/local/bin/ffprobe",
                "ffprobe",
            ],
            allow_imageio_ffmpeg=False,
        )

        return Settings(
            secret_key=getenv("SECRET_KEY", "dev-secret") or "dev-secret",
            frontend_origins=origins,
            upload_dir=upload_dir,
            output_dir=output_dir,
            whisper_provider=(getenv("WHISPER_PROVIDER", "mock") or "mock").lower(),
            groq_api_key=getenv("GROQ_API_KEY", None),
            groq_model=getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
            or "llama-3.1-70b-versatile",
            ffmpeg_bin=ffmpeg_bin,
            ffprobe_bin=ffprobe_bin,
            enable_subtitles=getbool("ENABLE_SUBTITLES", True),
        )


def _resolve_binary(
    *,
    preferred: str,
    fallback_candidates: list[str],
    allow_imageio_ffmpeg: bool,
) -> str:
    # If preferred is an absolute path that exists, use it.
    if os.path.isabs(preferred) and os.path.exists(preferred):
        return preferred
    # If preferred is in PATH, use it.
    found = shutil.which(preferred)
    if found:
        return found
    # Check candidates.
    for c in fallback_candidates:
        if os.path.isabs(c) and os.path.exists(c):
            return c
        hit = shutil.which(c)
        if hit:
            return hit

    if allow_imageio_ffmpeg:
        try:
            from imageio_ffmpeg import get_ffmpeg_exe

            return get_ffmpeg_exe()
        except Exception:
            pass

    return preferred

