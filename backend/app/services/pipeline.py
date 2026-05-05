from __future__ import annotations

import logging
import os
import threading

from app.domain.models import (
    ClipResult,
    JobResult,
    JobState,
    PipelineStep,
)
from app.services.clip_detection import detect_clips
from app.services.ffmpeg import probe
from app.services.groq_client import GroqClient
from app.services.jobs_store import JOBS
from app.services.metadata import generate_metadata
from app.services.transcription import transcribe
from app.services.video_processing import process_clip

logger = logging.getLogger(__name__)


def start_pipeline_async(*, job_id: str, input_path: str, settings) -> None:
    t = threading.Thread(
        target=_run_pipeline,
        kwargs={"job_id": job_id, "input_path": input_path, "settings": settings},
        daemon=True,
    )
    t.start()


def _run_pipeline(*, job_id: str, input_path: str, settings) -> None:
    try:
        JOBS.update(job_id, state=JobState.running, step=PipelineStep.transcribe, progress=0.05, message="Starting")

        job_dir = os.path.join(settings.output_dir, job_id)
        os.makedirs(job_dir, exist_ok=True)

        info = probe(settings.ffprobe_bin, input_path, ffmpeg_bin=settings.ffmpeg_bin)

        # 1) Transcribe
        JOBS.update(job_id, step=PipelineStep.transcribe, progress=0.1, message="Transcribing…")
        transcript = transcribe(input_path=input_path, settings=settings)
        JOBS.update(job_id, progress=0.3, message="Transcription complete")

        # 2) Detect clips
        JOBS.update(job_id, step=PipelineStep.detect_clips, progress=0.35, message="Detecting clips…")
        groq = GroqClient(api_key=settings.groq_api_key, model=settings.groq_model) if settings.groq_api_key else None
        clip_plans = detect_clips(
            transcript_text=transcript.text,
            duration_s=info.duration_s,
            groq=groq,
            target_count=4,
        )
        JOBS.update(job_id, progress=0.5, message=f"Selected {len(clip_plans)} clips")

        # 3) Process videos
        JOBS.update(job_id, step=PipelineStep.process_videos, progress=0.55, message="Processing clips…")
        clip_results: list[ClipResult] = []
        for i, plan in enumerate(clip_plans, start=1):
            JOBS.update(
                job_id,
                progress=0.55 + (0.35 * (i - 1) / max(1, len(clip_plans))),
                message=f"Rendering clip {i}/{len(clip_plans)}…",
            )
            assets = process_clip(
                job_dir=job_dir,
                clip_idx=i,
                plan=plan,
                input_path=input_path,
                ffmpeg_bin=settings.ffmpeg_bin,
                transcript_segments=transcript.segments,
                enable_subtitles=settings.enable_subtitles,
            )
            clip_results.append(ClipResult(plan=plan, assets=assets))

        JOBS.update(job_id, progress=0.9, message="Video processing complete")

        # 4) Metadata
        JOBS.update(job_id, step=PipelineStep.generate_metadata, progress=0.92, message="Generating metadata…")
        meta = generate_metadata(
            transcript_text=transcript.text,
            clip_titles=[c.plan.title for c in clip_results],
            groq=groq,
        )
        JOBS.update(job_id, progress=0.97, message="Finalizing…", step=PipelineStep.finalize)

        result = JobResult(
            transcript_text=transcript.text,
            clips=clip_results,
            metadata=meta,
        )
        JOBS.update(job_id, state=JobState.succeeded, progress=1.0, message="Done", result=result)
        logger.info("Job %s succeeded", job_id)

    except Exception as e:
        logger.exception("Job %s failed: %s", job_id, e)
        JOBS.update(job_id, state=JobState.failed, step=PipelineStep.finalize, progress=1.0, error=str(e))

