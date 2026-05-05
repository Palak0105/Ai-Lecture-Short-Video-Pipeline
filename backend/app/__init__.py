from __future__ import annotations

import os

from flask import Flask
from flask_cors import CORS

from app.routes.jobs import jobs_bp
from app.routes.assets import assets_bp
from app.services.logging import configure_logging
from app.services.settings import Settings


def create_app() -> Flask:
    settings = Settings.from_env()
    configure_logging()

    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.secret_key
    app.config["SETTINGS"] = settings

    CORS(
        app,
        resources={r"/api/*": {"origins": settings.frontend_origins}},
        supports_credentials=False,
    )

    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs(settings.output_dir, exist_ok=True)

    app.register_blueprint(jobs_bp, url_prefix="/api")
    app.register_blueprint(assets_bp, url_prefix="/api")

    @app.get("/api/health")
    def health():
        return {"ok": True}

    return app

