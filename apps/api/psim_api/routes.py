"""Endpoints of the API for traces, jobs and the audit log (SAD B7-3).

Each endpoint needs a token, except `/ready`. It has no data of a trace.
"""

from collections.abc import Mapping, Sequence
from http import HTTPStatus
from typing import Annotated, Final

from fastapi import APIRouter, Depends, Header, Query, Request, Response
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from psim_api.job_views import PREFIX, JobView, build_job_view
from psim_api.paging import PageParameters
from psim_api.problems import Problem
from psim_api.services import (
    VIEWER_COOKIE,
    BearerParameter,
    CallerParameter,
    ServicesParameter,
    ViewerParameter,
)
from psim_core.access.usecases.check_viewer_access_use_case import (
    CheckViewerAccessUseCase,
)
from psim_core.access.usecases.read_audit_log_use_case import (
    ReadAuditLogUseCase,
)
from psim_core.intake.usecases.append_upload_use_case import (
    AppendUploadUseCase,
)
from psim_core.intake.usecases.cancel_job_use_case import CancelJobUseCase
from psim_core.intake.usecases.list_traces_use_case import ListTracesUseCase
from psim_core.intake.usecases.queue_ingest_use_case import QueueIngestUseCase
from psim_core.intake.usecases.read_job_use_case import ReadJobUseCase
from psim_core.intake.usecases.read_trace_use_case import (
    ReadTraceUseCase,
    TraceDetails,
)
from psim_core.intake.usecases.read_upload_use_case import ReadUploadUseCase
from psim_core.intake.usecases.start_upload_use_case import StartUploadUseCase
from psim_core.model import Trace
from psim_core.model.audit import AuditQuery
from psim_core.model.errors import InputDataError, TemporaryError
from psim_core.model.jobs import IngestRequest, JobId
from psim_core.model.uploads import Upload, UploadId, UploadRequest
from psim_core.model.vocabulary import Role, TraceClass

# A part goes into the memory of the server.
PART_LIMIT: Final = 16 * 1024**2
# The place of the published files on the proxy (table B7-2).
_STATIC_ROOT: Final = "/static/"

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


class TracePersonView(BaseModel):
    """A person on the list of a trace."""

    subject: str
    name: str | None
    role: Role
    since: AwareDatetime


class TraceView(Trace):
    """A trace and its people. The first custodian sent the trace first."""

    people: Sequence[TracePersonView]


class TracePage(BaseModel):
    """Some traces, the one that came last first."""

    items: Sequence[TraceView]
    next_cursor: str | None


class PersonView(BaseModel):
    """The person behind a token, as PSIM knows this person."""

    subject: str
    name: str | None
    roles: Sequence[Role]


class AuditParameters(AuditQuery):
    """The query of the audit log. The values come as text."""

    model_config = ConfigDict(strict=False)


class AuditEventView(BaseModel):
    """One event of the audit log (table G1-6), as the log holds it."""

    seq: int
    at: str
    actor: str
    actor_role: str | None = None
    actor_method: str
    action: str
    object_kind: str
    object_id: str
    result: str
    reason: str | None = None
    origin_address: str | None = None
    session_id: str | None = None
    details: Mapping[str, str | int | bool]
    prev_hash: str | None
    hash: str


@router.get("/ready")
def check_ready(services: ServicesParameter) -> dict[str, str]:
    """Tell whether the database, the uploads and a worker are ready."""
    if not services.uploads.is_writable():
        raise TemporaryError("the waiting directory is not writable")
    if not services.jobs.has_worker():
        raise TemporaryError("no worker is alive")
    return {"status": "ready"}


@router.get("/me")
def get_person(caller: CallerParameter) -> PersonView:
    """Tell the web application which screens the caller can use.

    Only the API knows the claim with the roles. To hide a screen is no
    protection: each endpoint asks the policy.
    """
    identity = caller.identity
    return PersonView(
        subject=identity.subject,
        name=identity.name,
        roles=[role for role in Role if role in identity.roles],
    )


@router.put("/viewer-session", status_code=HTTPStatus.NO_CONTENT)
def open_viewer_session(
    caller: CallerParameter,
    credentials: BearerParameter,
    request: Request,
    response: Response,
    services: ServicesParameter,
) -> None:
    """Let this browser read the published files, as long as the token lives.

    The cookie holds the token itself, so the server keeps no session. No
    script can read the cookie.
    """
    CheckViewerAccessUseCase(services.guard).execute(caller)
    response.set_cookie(
        VIEWER_COOKIE,
        credentials.credentials if credentials else "",
        path=_STATIC_ROOT,
        httponly=True,
        samesite="strict",
        # Only the developer machine has no HTTPS.
        secure=request.url.scheme == "https",
    )


@router.get("/viewer-session", status_code=HTTPStatus.NO_CONTENT)
def check_viewer_session(
    viewer: ViewerParameter, services: ServicesParameter
) -> None:
    """Answer the proxy, which asks before it sends a published file."""
    CheckViewerAccessUseCase(services.guard).execute(viewer)


@router.delete("/viewer-session", status_code=HTTPStatus.NO_CONTENT)
def close_viewer_session(caller: CallerParameter, response: Response) -> None:
    """Take the cookie away from this browser."""
    del caller
    response.delete_cookie(VIEWER_COOKIE, path=_STATIC_ROOT)


@router.post("/uploads", status_code=HTTPStatus.CREATED)
def create_upload(
    caller: CallerParameter,
    upload: UploadRequest,
    response: Response,
    services: ServicesParameter,
) -> Upload:
    """Start the upload of one file."""
    use_case = StartUploadUseCase(
        services.uploads, services.guard, services.upload_limit
    )
    created = use_case.execute(upload, caller)
    response.headers["Location"] = f"{PREFIX}/uploads/{created.upload_id}"
    return created


@router.get("/uploads/{upload_id}")
def get_upload(
    caller: CallerParameter, upload_id: UploadId, services: ServicesParameter
) -> Upload:
    """Tell how much of a file is there, to continue after a break."""
    use_case = ReadUploadUseCase(services.uploads, services.guard)
    return use_case.execute(upload_id, caller)


async def _read_part(request: Request) -> bytes:
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > PART_LIMIT:
            raise InputDataError(f"the limit of one part is {PART_LIMIT} bytes")
    return bytes(data)


@router.patch("/uploads/{upload_id}")
def append_part(
    # The caller comes first: nobody else may send 16 MiB into the memory.
    caller: CallerParameter,
    upload_id: UploadId,
    upload_offset: Annotated[int, Header(ge=0)],
    part: Annotated[bytes, Depends(_read_part)],
    services: ServicesParameter,
) -> Upload:
    """Add a part. The header `Upload-Offset` is the place of its start."""
    use_case = AppendUploadUseCase(services.uploads, services.guard)
    return use_case.execute(upload_id, upload_offset, part, caller)


@router.post("/traces", status_code=HTTPStatus.ACCEPTED)
def create_trace(
    caller: CallerParameter,
    trace: NewTrace,
    response: Response,
    services: ServicesParameter,
) -> JobView:
    """Queue S1 for the uploads. S2 follows by itself."""
    request = IngestRequest.from_document(trace.model_dump(mode="json"))
    use_case = QueueIngestUseCase(
        services.uploads, services.jobs, services.guard
    )
    job_id = use_case.execute(request, caller)
    response.headers["Location"] = f"{PREFIX}/jobs/{job_id}"
    return build_job_view(services.jobs.retrieve(job_id), None)


@router.get("/traces")
def list_traces(
    caller: CallerParameter,
    query: Annotated[PageParameters, Query()],
    services: ServicesParameter,
) -> TracePage:
    """Return the traces that the caller may see, the last one first."""
    use_case = ListTracesUseCase(services.entries, services.guard)
    page = use_case.execute(query.build_page(), caller)
    return TracePage(
        items=[_build_trace_view(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.get("/traces/{trace_id}")
def get_trace(
    caller: CallerParameter, trace_id: str, services: ServicesParameter
) -> TraceView:
    """Return the catalog entry of a trace, and its people."""
    use_case = ReadTraceUseCase(services.entries, services.guard)
    return _build_trace_view(use_case.execute(trace_id, caller))


def _build_trace_view(details: TraceDetails) -> TraceView:
    return TraceView(
        **details.trace.model_dump(),
        people=[
            TracePersonView(**person.model_dump()) for person in details.people
        ],
    )


@router.get("/jobs/{job_id}")
def get_job(
    caller: CallerParameter, job_id: int, services: ServicesParameter
) -> JobView:
    """Return the state of a job, and its result or its error."""
    use_case = ReadJobUseCase(services.jobs, services.entries, services.guard)
    return build_job_view(*use_case.execute(JobId(job_id), caller))


@router.post("/jobs/{job_id}/cancel")
def cancel_job(
    caller: CallerParameter, job_id: int, services: ServicesParameter
) -> JobView:
    """Cancel a job that did not start."""
    use_case = CancelJobUseCase(services.jobs, services.entries, services.guard)
    return build_job_view(use_case.execute(JobId(job_id), caller), None)


@router.get("/audit")
def get_audit_events(
    caller: CallerParameter,
    query: Annotated[AuditParameters, Query()],
    services: ServicesParameter,
) -> list[AuditEventView]:
    """Return events of the audit log, the newest one first."""
    use_case = ReadAuditLogUseCase(services.events, services.guard)
    return [
        AuditEventView.model_validate(
            {
                **event.content,
                "seq": event.seq,
                "prev_hash": event.prev_hash,
                "hash": event.hash,
            }
        )
        for event in use_case.execute(query, caller)
    ]
