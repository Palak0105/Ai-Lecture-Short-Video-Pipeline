from __future__ import annotations

import os

from flask import Blueprint, current_app, send_from_directory

from app.domain.models import error_response

assets_bp = Blueprint("assets", __name__)


@assets_bp.get("/assets/<job_id>/<path:filename>")
def get_asset(job_id: str, filename: str):
    settings = current_app.config["SETTINGS"]
    job_dir = os.path.join(settings.output_dir, job_id)
    full_path = os.path.normpath(os.path.join(job_dir, filename))
    if not full_path.startswith(os.path.abspath(job_dir)):
        return error_response("Invalid path."), 400
    if not os.path.exists(full_path):
        return error_response("Asset not found."), 404
    return send_from_directory(job_dir, filename, as_attachment=False)

