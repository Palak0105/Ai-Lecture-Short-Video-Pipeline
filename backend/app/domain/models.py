from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Literal, TypedDict, cast


class JobState(str, Enum):
    queued = "queued"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"


class PipelineStep(str, Enum):
    upload = "upload"
    transcribe = "transcribe"
    detect_clips = "detect_clips"
    process_videos = "process_videos"
    generate_metadata = "generate_metadata"
    finalize = "finalize"


@dataclass(frozen=True)
class ClipPlan:
    start: str  # mm:ss
    end: str  # mm:ss
    title: str
    description: str = ""
    score: float | None = None  # 0-1

    @staticmethod
    def from_dict(d: dict[str, Any]) -> "ClipPlan":
        return ClipPlan(
            start=str(d.get("start", "")).strip(),
            end=str(d.get("end", "")).strip(),
            title=str(d.get("title", "")).strip() or "Untitled clip",
            description=str(d.get("description", "")).strip(),
            score=(float(d["score"]) if d.get("score") is not None else None),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ClipAssets:
    vertical: str
    horizontal: str
    subtitles_vtt: str | None = None
    thumbnail: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ClipResult:
    plan: ClipPlan
    assets: ClipAssets

    def to_dict(self) -> dict[str, Any]:
        return {"plan": self.plan.to_dict(), "assets": self.assets.to_dict()}


@dataclass(frozen=True)
class Metadata:
    video_title: str
    description: str
    hashtags: list[str]

    @staticmethod
    def from_dict(d: dict[str, Any]) -> "Metadata":
        hashtags = d.get("hashtags", [])
        if not isinstance(hashtags, list):
            hashtags = []
        return Metadata(
            video_title=str(d.get("video_title", "")).strip() or "Lecture Highlights",
            description=str(d.get("description", "")).strip()
            or "Auto-generated short clips from the uploaded lecture video.",
            hashtags=[str(x).strip() for x in hashtags if str(x).strip()],
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class JobResult:
    transcript_text: str
    clips: list[ClipResult]
    metadata: Metadata

    def to_dict(self) -> dict[str, Any]:
        return {
            "transcript_text": self.transcript_text,
            "clips": [c.to_dict() for c in self.clips],
            "metadata": self.metadata.to_dict(),
        }


@dataclass(frozen=True)
class JobStatus:
    job_id: str
    state: JobState
    step: PipelineStep
    progress: float = 0.0
    message: str | None = None
    error: str | None = None
    result: JobResult | None = None
    created_at: float = 0.0
    updated_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        # Enums to values
        d["state"] = self.state.value
        d["step"] = self.step.value
        if self.result is not None:
            d["result"] = self.result.to_dict()
        return d


class ErrorResponse(TypedDict):
    ok: Literal[False]
    error: str
    details: Any | None


def error_response(error: str, *, details: Any | None = None) -> ErrorResponse:
    return cast(ErrorResponse, {"ok": False, "error": error, "details": details})

