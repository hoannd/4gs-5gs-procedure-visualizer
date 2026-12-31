"""A job as the endpoints return it."""

import hashlib
from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Final

from fastapi import Depends, Header, Request, Response
from pydantic import BaseModel

from psim_api.problems import Problem, build_problem, find_status
from psim_api.services import CallerParameter, Services, ServicesParameter
from psim_core.model.jobs import ClientKey, Job, JobId, JobOutcome
from psim_core.model.vocabulary import JobState, Stage
from psim_core.ports.for_queueing_jobs import ForQueueingJobs

PREFIX: Final = "/api/v1"


class JobView(BaseModel):
    """A job as a client sees it."""

    job_id: JobId
    stage: Stage
    state: JobState
    attempts: int
    trace_id: str | None
    # Answer of the stage. For S1 it is the trace ID,
    # for S3 the manifest, for S5 and S6 the revision, for S7 the binding set,
    # and for S9 the pack or the binding set that went back.
    result: str | None = None
    # Job of the next stage, which starts by itself.
    next_job_id: JobId | None = None
    error: Problem | None = None


def build_job_view(job: Job, outcome: JobOutcome | None = None) -> JobView:
    """Return the view. A job that is not over has no outcome."""
    view = JobView(
        job_id=job.job_id,
        stage=job.request.stage,
        state=job.state,
        attempts=job.attempts,
        trace_id=job.request.trace_id,
    )
    if outcome is None:
        return view
    view.result = outcome.result
    view.next_job_id = outcome.next_job_id
    if outcome.error:
        view.error = build_problem(
            find_status(outcome.error.code),
            outcome.error.code,
            outcome.error.detail,
            f"{PREFIX}/jobs/{job.job_id}",
            job_id=job.job_id,
        )
    return view


@dataclass(frozen=True, slots=True)
class JobStarter:
    """Start the job that a request asks for, and only once."""

    services: Services
    response: Response
    subject: str
    client_key: ClientKey | None

    def start(self, queue: Callable[[ForQueueingJobs], JobId]) -> JobView:
        """Return the view of the job, and tell where the client finds it.

        Args:
            queue: Checks the request, and adds its job to the given queue.
        """
        job_id = self.services.repeats.queue_once(
            self.subject, self.client_key, queue
        )
        self.response.headers["Location"] = f"{PREFIX}/jobs/{job_id}"
        return build_job_view(self.services.jobs.retrieve(job_id))


async def _build_starter(
    caller: CallerParameter,
    services: ServicesParameter,
    request: Request,
    response: Response,
    idempotency_key: Annotated[
        str | None,
        Header(
            pattern=r"^[A-Za-z0-9_-]{16,64}$",
            description="A new UUID for each request. The same request with "
            "the same key gives the same job.",
        ),
    ] = None,
) -> JobStarter:
    subject = caller.identity.subject
    client_key = None
    if idempotency_key is not None:
        content = f"{request.method} {request.url.path}\n".encode()
        client_key = ClientKey(
            subject=subject,
            key=idempotency_key,
            fingerprint=hashlib.sha256(
                content + await request.body()
            ).hexdigest(),
        )
    return JobStarter(services, response, subject, client_key)


StarterParameter = Annotated[JobStarter, Depends(_build_starter)]
