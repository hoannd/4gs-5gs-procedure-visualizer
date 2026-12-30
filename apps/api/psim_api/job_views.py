"""A job as the endpoints return it."""

from http import HTTPStatus
from typing import Final

from pydantic import BaseModel

from psim_api.problems import Problem, build_problem
from psim_core.model.errors import InputDataError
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
    # for S3 the manifest, for S5 and S6 the revision.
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
            HTTPStatus.UNPROCESSABLE_CONTENT
            if outcome.error.code == InputDataError.code
            else HTTPStatus.INTERNAL_SERVER_ERROR,
            outcome.error.code,
            outcome.error.detail,
            f"{PREFIX}/jobs/{job.job_id}",
            job_id=job.job_id,
        )
    return view
