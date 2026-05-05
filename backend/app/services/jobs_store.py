from __future__ import annotations

import threading
import time
from dataclasses import dataclass

from app.domain.models import JobState, JobStatus, PipelineStep


@dataclass
class StoredJob:
    status: JobStatus
    input_path: str


class JobsStore:
    """
    In-memory store suitable for local runs. For production, swap with Redis/DB.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._jobs: dict[str, StoredJob] = {}

    def create(self, job_id: str, input_path: str) -> JobStatus:
        now = time.time()
        status = JobStatus(
            job_id=job_id,
            state=JobState.queued,
            step=PipelineStep.upload,
            progress=0.0,
            created_at=now,
            updated_at=now,
        )
        with self._lock:
            self._jobs[job_id] = StoredJob(status=status, input_path=input_path)
        return status

    def get(self, job_id: str) -> StoredJob | None:
        with self._lock:
            return self._jobs.get(job_id)

    def update(
        self,
        job_id: str,
        *,
        state: JobState | None = None,
        step: PipelineStep | None = None,
        progress: float | None = None,
        message: str | None = None,
        error: str | None = None,
        result=None,
    ) -> JobStatus:
        with self._lock:
            stored = self._jobs[job_id]
            st = stored.status
            stored.status = JobStatus(
                job_id=st.job_id,
                state=state if state is not None else st.state,
                step=step if step is not None else st.step,
                progress=progress if progress is not None else st.progress,
                message=message if message is not None else st.message,
                error=error if error is not None else st.error,
                result=result if result is not None else st.result,
                created_at=st.created_at,
                updated_at=time.time(),
            )
            return stored.status


JOBS = JobsStore()

