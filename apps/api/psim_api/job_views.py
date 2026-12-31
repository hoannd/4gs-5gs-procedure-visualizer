"""A job as the endpoints return it."""

from typing import Final

from fastapi import Response
from pydantic import BaseModel

from psim_api.problems import Problem, build_problem, find_status
from psim_api.services import Services
from psim_core.model.jobs import Job, JobId, JobOutcome
from psim_core.model.vocabulary import JobState, Stage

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


def accept_job(
    job_id: JobId, response: Response, services: Services
) -> JobView:
    """Return the view of a new job, and tell where the client finds it."""
    response.headers["Location"] = f"{PREFIX}/jobs/{job_id}"
    return build_job_view(services.jobs.retrieve(job_id))
