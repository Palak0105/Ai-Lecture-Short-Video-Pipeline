from __future__ import annotations

import logging
import os
import uuid

from flask import Blueprint, current_app, request

from app.domain.models import error_response
from app.services.jobs_store import JOBS
from app.services.pipeline import start_pipeline_async

logger = logging.getLogger(__name__)

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.post("/jobs")
def create_job():
    settings = current_app.config["SETTINGS"]

    if "video" not in request.files:
        return error_response("Missing multipart field 'video'."), 400

    f = request.files["video"]
    if not f.filename:
        return error_response("Empty filename."), 400

    job_id = uuid.uuid4().hex
    _, ext = os.path.splitext(f.filename)
    ext = ext if ext else ".mp4"

    upload_path = os.path.join(settings.upload_dir, f"{job_id}{ext}")
    os.makedirs(settings.upload_dir, exist_ok=True)
    f.save(upload_path)

    status = JOBS.create(job_id, upload_path)
    logger.info("Created job %s for %s", job_id, upload_path)

    start_pipeline_async(job_id=job_id, input_path=upload_path, settings=settings)

    return {"ok": True, "job_id": job_id, "status": status.to_dict()}, 201


@jobs_bp.get("/jobs/<job_id>")
def get_job(job_id: str):
    stored = JOBS.get(job_id)
    if not stored:
        return error_response("Job not found."), 404
    return {"ok": True, "status": stored.status.to_dict()}, 200


@jobs_bp.get("/groq/ping")
def groq_ping():
    settings = current_app.config["SETTINGS"]
    if not settings.groq_api_key:
        return error_response("GROQ_API_KEY not configured."), 400
    try:
        from app.services.groq_client import GroqClient

        GroqClient(api_key=settings.groq_api_key, model=settings.groq_model).ping()
        return {"ok": True}, 200
    except Exception as e:
        logger.exception("Groq ping failed: %s", e)
        return error_response("Groq ping failed.", details=str(e)), 502

