"""Job queue in PostgreSQL with Procrastinate."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Final

import procrastinate
from procrastinate import exceptions
from procrastinate.jobs import Status

from psim_core.model.errors import NotFoundError, TemporaryError
from psim_core.model.jobs import Job, JobId, JobRequest
from psim_core.model.vocabulary import JobState

# The worker registers its handler under this name.
RUN_STAGE_TASK: Final = "psim.run_stage"

_STATES: Final = {
    Status.TODO: JobState.QUEUED,
    Status.DOING: JobState.RUNNING,
    Status.ABORTING: JobState.RUNNING,
    Status.SUCCEEDED: JobState.SUCCEEDED,
    Status.FAILED: JobState.FAILED,
    Status.CANCELLED: JobState.CANCELLED,
    Status.ABORTED: JobState.CANCELLED,
}


class ProcrastinateJobsAdapter:
    """Adapter of ForQueueingJobs.

    The lock of a job is its trace. Procrastinate never runs two jobs with
    the same lock at the same time, and starts them in order.
    """

    def __init__(self, app: procrastinate.App) -> None:
        """Use an open app with a connector for PostgreSQL."""
        self._app = app

    def enqueue(self, request: JobRequest) -> JobId:
        """Add a job. It runs after the older jobs of the same trace."""
        task = self._app.configure_task(
            RUN_STAGE_TASK, allow_unknown=True, lock=request.trace_id
        )
        with _convert_errors():
            return JobId(task.defer(request=request.model_dump(mode="json")))

    def retrieve(self, job_id: JobId) -> Job:
        """Return a job and its state."""
        with _convert_errors():
            jobs = self._app.job_manager.list_jobs(id=job_id)
        if not jobs:
            raise NotFoundError(f"the queue has no job {job_id}")
        return Job(
            job_id=job_id,
            request=JobRequest.from_document(jobs[0].task_kwargs["request"]),
            state=_STATES[Status(jobs[0].status)],
            attempts=jobs[0].attempts,
        )

    def cancel(self, job_id: JobId) -> bool:
        """Cancel a job that did not start. Return False when it started."""
        with _convert_errors():
            return self._app.job_manager.cancel_job_by_id(job_id)


@contextmanager
def _convert_errors() -> Iterator[None]:
    try:
        yield
    except exceptions.ConnectorException as err:
        raise TemporaryError("the job queue does not answer") from err
