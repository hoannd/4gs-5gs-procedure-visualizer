"""Job queue in PostgreSQL with Procrastinate."""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from typing import Final

import procrastinate
from procrastinate import exceptions
from procrastinate.jobs import Status

from psim_core.model.errors import (
    ConflictError,
    NotFoundError,
    TemporaryError,
)
from psim_core.model.jobs import Job, JobId, JobRequest
from psim_core.model.vocabulary import JobState, Stage

# The worker registers its handler under this name.
RUN_STAGE_TASK: Final = "psim.run_stage"
# A worker writes its heartbeat each 10 seconds.
WORKER_TIMEOUT_SECONDS: Final = 30

_LIVE_WORKERS: Final = (
    "SELECT count(*) AS count FROM procrastinate_workers "
    "WHERE last_heartbeat > now() - make_interval(secs => %(seconds)s)"
)
# The program itself has no way to delete one job. Its events go with it.
_REMOVE_JOB: Final = (
    "DELETE FROM procrastinate_jobs "
    "WHERE id = %(job_id)s AND status NOT IN ('todo', 'doing', 'aborting')"
)

# No index: an installation has some thousand jobs.
_FIND_KEY: Final = (
    "SELECT min(id) AS id FROM procrastinate_jobs "
    "WHERE task_name = %(task)s "
    "AND args #>> '{request,client_key,subject}' = %(subject)s "
    "AND args #>> '{request,client_key,key}' = %(key)s"
)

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
    the same lock at the same time, and starts them in order. The trace of S1
    is not known yet, so all jobs of S1 have one lock.
    """

    def __init__(self, app: procrastinate.App) -> None:
        """Use an open app with a connector for PostgreSQL."""
        self._app = app

    def enqueue(self, request: JobRequest) -> JobId:
        """Add a job. It runs after the older jobs of the same trace."""
        task = self._app.configure_task(
            RUN_STAGE_TASK, allow_unknown=True, lock=_get_lock(request)
        )
        with _convert_errors():
            return JobId(task.defer(request=request.model_dump(mode="json")))

    def retrieve(self, job_id: JobId) -> Job:
        """Return a job and its state."""
        with _convert_errors():
            # The worker has jobs of its own in the same queue.
            jobs = self._app.job_manager.list_jobs(
                id=job_id, task=RUN_STAGE_TASK
            )
        if not jobs:
            raise NotFoundError(f"the queue has no job {job_id}")
        return _convert_job(jobs[0])

    def retrieve_trace_jobs(self, trace_id: str) -> Sequence[Job]:
        """Return the jobs of S2 to S9 for a trace, the oldest one first."""
        with _convert_errors():
            jobs = self._app.job_manager.list_jobs(
                lock=trace_id, task=RUN_STAGE_TASK
            )
        return sorted(map(_convert_job, jobs), key=lambda job: job.job_id)

    def retrieve_open_ingests(self) -> Sequence[Job]:
        """Return the jobs of S1 that wait or run."""
        with _convert_errors():
            jobs = self._app.job_manager.list_jobs(
                lock=Stage.INGEST.value, task=RUN_STAGE_TASK
            )
        return [
            job
            for job in map(_convert_job, jobs)
            if job.state in {JobState.QUEUED, JobState.RUNNING}
        ]

    def retrieve_by_key(self, subject: str, key: str) -> Job | None:
        """Return the job that a person asked for with this key, if any."""
        with _convert_errors():
            row = self._app.connector.get_sync_connector().execute_query_one(
                _FIND_KEY, task=RUN_STAGE_TASK, subject=subject, key=key
            )
        return None if row["id"] is None else self.retrieve(JobId(row["id"]))

    def remove(self, job_id: JobId) -> None:
        """Delete a job that ended. A missing job is not an error."""
        with _convert_errors():
            self._app.connector.get_sync_connector().execute_query(
                _REMOVE_JOB, job_id=job_id
            )
        try:
            self.retrieve(job_id)
        except NotFoundError:
            return
        raise ConflictError(f"job {job_id} did not end")

    def cancel(self, job_id: JobId) -> bool:
        """Cancel a job that did not start. Return False when it started."""
        try:
            self.retrieve(job_id)
        except NotFoundError:
            return False
        with _convert_errors():
            return self._app.job_manager.cancel_job_by_id(job_id)

    def has_worker(self) -> bool:
        """Tell whether a worker gave a sign of life a short time ago."""
        with _convert_errors():
            row = self._app.connector.get_sync_connector().execute_query_one(
                _LIVE_WORKERS, seconds=WORKER_TIMEOUT_SECONDS
            )
        return bool(row["count"])


@contextmanager
def open_jobs_adapter(database_url: str) -> Iterator[ProcrastinateJobsAdapter]:
    """Give the queue, and close its connections at the end."""
    connector = procrastinate.SyncPsycopgConnector(conninfo=database_url)
    with procrastinate.App(connector=connector).open() as app:
        yield ProcrastinateJobsAdapter(app)


def _convert_job(job: procrastinate.jobs.Job) -> Job:
    if job.id is None:
        raise ValueError("a job of the queue has no number")
    return Job(
        job_id=JobId(job.id),
        request=JobRequest.from_document(job.task_kwargs["request"]),
        state=_STATES[Status(job.status)],
        attempts=job.attempts,
    )


def _get_lock(request: JobRequest) -> str:
    return request.trace_id or request.stage.value


@contextmanager
def _convert_errors() -> Iterator[None]:
    try:
        yield
    except exceptions.ConnectorException as err:
        raise TemporaryError("the job queue does not answer") from err
