from __future__ import annotations

import logging
import os

from app.domain.models import ClipAssets, ClipPlan
from app.services.ffmpeg import (
    burn_subtitles,
    cut_segment,
    extract_thumbnail,
    render_horizontal_16_9,
    render_vertical_9_16,
)
from app.services.subtitles import make_vtt_for_range
from app.services.timecode import mmss_to_seconds
from app.services.transcription import TranscriptSegment

logger = logging.getLogger(__name__)


def process_clip(
    *,
    job_dir: str,
    clip_idx: int,
    plan: ClipPlan,
    input_path: str,
    ffmpeg_bin: str,
    transcript_segments: list[TranscriptSegment],
    enable_subtitles: bool,
) -> ClipAssets:
    clips_dir = os.path.join(job_dir, "clips")
    os.makedirs(clips_dir, exist_ok=True)

    start_s = mmss_to_seconds(plan.start)
    end_s = mmss_to_seconds(plan.end)

    raw_path = os.path.join(clips_dir, f"clip_{clip_idx:02d}_raw.mp4")
    cut_segment(ffmpeg_bin, input_path, start_s=start_s, end_s=end_s, output_path=raw_path)

    horiz_path = os.path.join(clips_dir, f"clip_{clip_idx:02d}_16x9.mp4")
    vert_path = os.path.join(clips_dir, f"clip_{clip_idx:02d}_9x16.mp4")
    render_horizontal_16_9(ffmpeg_bin, raw_path, output_path=horiz_path)
    render_vertical_9_16(ffmpeg_bin, raw_path, output_path=vert_path)

    thumb_path = os.path.join(clips_dir, f"clip_{clip_idx:02d}_thumb.jpg")
    extract_thumbnail(ffmpeg_bin, raw_path, at_s=0.2, output_path=thumb_path)

    subtitles_vtt_rel: str | None = None
    if enable_subtitles:
        vtt_path = os.path.join(clips_dir, f"clip_{clip_idx:02d}.vtt")
        vtt = make_vtt_for_range(transcript_segments, start_s=start_s, end_s=end_s)
        with open(vtt_path, "w", encoding="utf-8") as f:
            f.write(vtt)

        # Burn subtitles into vertical version for better engagement.
        subbed_vert_path = os.path.join(clips_dir, f"clip_{clip_idx:02d}_9x16_subbed.mp4")
        try:
            burn_subtitles(ffmpeg_bin, vert_path, vtt_path=vtt_path, output_path=subbed_vert_path)
            vert_path = subbed_vert_path
        except Exception as e:
            logger.warning("Subtitle burn failed for clip %d: %s", clip_idx, e)

        subtitles_vtt_rel = os.path.relpath(vtt_path, job_dir)

    # Return paths relative to job_dir for /api/assets/<job_id>/<filename>
    return ClipAssets(
        vertical=os.path.relpath(vert_path, job_dir),
        horizontal=os.path.relpath(horiz_path, job_dir),
        subtitles_vtt=subtitles_vtt_rel,
        thumbnail=os.path.relpath(thumb_path, job_dir),
    )

