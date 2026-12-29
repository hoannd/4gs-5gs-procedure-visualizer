"""Endpoints of the API for traces and jobs (SAD B7-3).

R0 has no login, so these endpoints accept only lab traces.
"""

from http import HTTPStatus
from typing import Annotated, Final

from fastapi import APIRouter, Depends, Header, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from psim_api.problems import Problem, build_problem
from psim_api.services import Services, ServicesParameter
from psim_core.intake.usecases.queue_ingest_use_case import QueueIngestUseCase
from psim_core.model import Trace
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
    TemporaryError,
)
from psim_core.model.jobs import IngestRequest, JobId
from psim_core.model.uploads import Upload, UploadRequest
from psim_core.model.vocabulary import JobState, Stage, TraceClass

PREFIX: Final = "/api/v1"
# A part goes into the memory of the server.
PART_LIMIT: Final = 16 * 1024**2

router = APIRouter(
    prefix=PREFIX,
    responses={"default": {"model": Problem, "description": "Problem"}},
)


class NewTraceFile(BaseModel):
    """A complete upload, and the name of its capture point."""

    model_config = ConfigDict(extra="forbid")

    upload_id: str
    capture_point: str


class NewTrace(BaseModel):
    """The files of one capture session."""

    model_config = ConfigDict(extra="forbid")

    trace_class: TraceClass
    files: list[NewTraceFile]
    # How far the clock of a capture point is ahead, in nanoseconds. S1
    # estimates the offset of each point that is not here.
    clock_offsets_ns: dict[str, int] = Field(default_factory=dict)


class JobView(BaseModel):
    """A job as a client sees it."""

    job_id: JobId
    stage: Stage
    state: JobState
    attempts: int
    trace_id: str | None
    # Answer of the stage. For S1 it is the trace ID.
    result: str | None = None
    # Job of the next stage, which starts by itself.
    next_job_id: JobId | None = None
    error: Problem | None = None


@router.get("/ready")
def check_ready(services: ServicesParameter) -> dict[str, str]:
    """Tell whether the database, the uploads and a worker are ready."""
    if not services.uploads.is_writable():
        raise TemporaryError("the waiting directory is not writable")
    if not services.jobs.has_worker():
        raise TemporaryError("no worker is alive")
    return {"status": "ready"}


@router.post("/uploads", status_code=HTTPStatus.CREATED)
def create_upload(
    upload: UploadRequest, response: Response, services: ServicesParameter
) -> Upload:
    """Start the upload of one file."""
    if upload.size > services.upload_limit:
        raise InputDataError(
            f"the limit of one file is {services.upload_limit} bytes"
        )
    created = services.uploads.create(upload)
    response.headers["Location"] = f"{PREFIX}/uploads/{created.upload_id}"
    return created


@router.get("/uploads/{upload_id}")
def get_upload(upload_id: str, services: ServicesParameter) -> Upload:
    """Tell how much of a file is there, to continue after a break."""
    return services.uploads.retrieve(upload_id)


async def _read_part(request: Request) -> bytes:
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > PART_LIMIT:
            raise InputDataError(f"the limit of one part is {PART_LIMIT} bytes")
    return bytes(data)


@router.patch("/uploads/{upload_id}")
def append_part(
    upload_id: str,
    upload_offset: Annotated[int, Header(ge=0)],
    part: Annotated[bytes, Depends(_read_part)],
    services: ServicesParameter,
) -> Upload:
    """Add a part. The header `Upload-Offset` is the place of its start."""
    return services.uploads.append(upload_id, upload_offset, part)


@router.post("/traces", status_code=HTTPStatus.ACCEPTED)
def create_trace(
    trace: NewTrace, response: Response, services: ServicesParameter
) -> JobView:
    """Queue S1 for the uploads. S2 follows by itself."""
    if trace.trace_class is not TraceClass.LAB:
        raise InputDataError("this version has no login, use only lab traces")
    request = IngestRequest.from_document(trace.model_dump(mode="json"))
    use_case = QueueIngestUseCase(services.uploads, services.jobs)
    job_id = use_case.execute(request)
    response.headers["Location"] = f"{PREFIX}/jobs/{job_id}"
    return _read_job(job_id, services)


@router.get("/traces/{trace_id}")
def get_trace(trace_id: str, services: ServicesParameter) -> Trace:
    """Return the catalog entry of a trace."""
    return services.entries.retrieve_trace(trace_id)


@router.get("/jobs/{job_id}")
def get_job(job_id: int, services: ServicesParameter) -> JobView:
    """Return the state of a job, and its result or its error."""
    return _read_job(JobId(job_id), services)


@router.post("/jobs/{job_id}/cancel")
def cancel_job(job_id: int, services: ServicesParameter) -> JobView:
    """Cancel a job that did not start."""
    job = JobId(job_id)
    services.jobs.retrieve(job)
    if not services.jobs.cancel(job):
        raise ConflictError(f"job {job_id} started already")
    return _read_job(job, services)


def _read_job(job_id: JobId, services: Services) -> JobView:
    job = services.jobs.retrieve(job_id)
    view = JobView(
        job_id=job_id,
        stage=job.request.stage,
        state=job.state,
        attempts=job.attempts,
        trace_id=job.request.trace_id,
    )
    # A job that waits for a new try has the error of the last one.
    if job.state not in {JobState.SUCCEEDED, JobState.FAILED}:
        return view
    try:
        outcome = services.entries.retrieve_job_outcome(job_id)
    except NotFoundError:
        return view
    view.result = outcome.result
    view.next_job_id = outcome.next_job_id
    if outcome.error:
        view.error = build_problem(
            HTTPStatus.UNPROCESSABLE_CONTENT
            if outcome.error.code == InputDataError.code
            else HTTPStatus.INTERNAL_SERVER_ERROR,
            outcome.error.code,
            outcome.error.detail,
            f"{PREFIX}/jobs/{job_id}",
            job_id=job_id,
        )
    return view
