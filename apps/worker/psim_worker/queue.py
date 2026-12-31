"""Connect the stage runner to the queue of Procrastinate."""

import asyncio
import logging
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Final

import procrastinate
from procrastinate import JobContext
from procrastinate.jobs import Job, Status
from procrastinate.retry import BaseRetryStrategy, RetryDecision

from psim_adapters.procrastinate_jobs_adapter import (
    RUN_STAGE_TASK,
    WORKER_TIMEOUT_SECONDS,
)
from psim_core.model.jobs import JobId, JobRequest
from psim_worker.stage_runner import StageFailedError

_LOG: Final = logging.getLogger(__name__)
_FIRST_WAIT_SECONDS: Final = 5
_RECOVERY_LIMIT: Final = 3
_RECOVER_TASK: Final = "psim.recover_jobs"
_BACKUP_TASK: Final = "psim.check_backup_age"
_UPLOADS_TASK: Final = "psim.remove_idle_uploads"
_MAINTENANCE_QUEUE: Final = "maintenance"


class RetryByKind(BaseRetryStrategy):
    """Try again as often as table B4-5 allows, and wait longer each time."""

    def get_retry_decision(
        self, *, exception: BaseException, job: Job
    ) -> RetryDecision | None:
        """Return when to try again, or None for a final failure."""
        if (
            not isinstance(exception, StageFailedError)
            or job.attempts >= exception.retry_limit
        ):
            return None
        wait = _FIRST_WAIT_SECONDS * 3**job.attempts
        return RetryDecision(retry_in={"seconds": wait})


def build_app(
    database_url: str,
    run_stage: Callable[[JobId, JobRequest], None],
    abandon: Callable[[JobId], None],
    check_backup: Callable[[], None],
    remove_uploads: Callable[[], None],
) -> procrastinate.App:
    """Return the queue with the tasks of the worker.

    Args:
        database_url: Database with the tables of the queue.
        run_stage: Runs one job.
        abandon: Learns about a job that stopped its workers too often.
        check_backup: Warns when the last backup is too old.
        remove_uploads: Deletes the uploads that nobody continues.
    """
    app = procrastinate.App(
        connector=procrastinate.PsycopgConnector(conninfo=database_url)
    )

    @app.task(name=RUN_STAGE_TASK, pass_context=True, retry=RetryByKind())
    def handle_job(context: JobContext, request: Mapping[str, object]) -> None:
        # The queue gives an ID to each job that it stored.
        job_id = JobId(context.job.id or 0)
        run_stage(job_id, JobRequest.from_document(request))

    # A worker that dies leaves its job in the state `running`, and the job
    # keeps the lock of the trace. The result of a stage is written in one
    # operation, so a second run is safe.
    @app.periodic(cron="* * * * *")
    @app.task(
        name=_RECOVER_TASK,
        queue=_MAINTENANCE_QUEUE,
        queueing_lock=_RECOVER_TASK,
    )
    async def recover_jobs(timestamp: int) -> None:
        del timestamp
        manager = app.job_manager
        for job in await manager.get_stalled_jobs(
            seconds_since_heartbeat=WORKER_TIMEOUT_SECONDS
        ):
            if job.id is None:
                continue
            fields = {"job_id": job.id}
            if job.attempts >= _RECOVERY_LIMIT:
                # For example, a file that needs more memory than there is.
                _LOG.error("this job stops its worker, drop it", extra=fields)
                await asyncio.to_thread(abandon, JobId(job.id))
                await manager.finish_job_by_id_async(
                    job.id, status=Status.FAILED, delete_job=False
                )
            else:
                _LOG.warning(
                    "the worker of this job stopped, run it again",
                    extra=fields,
                )
                await manager.retry_job_by_id_async(
                    job.id, retry_at=datetime.now(UTC)
                )
        # This task runs each minute, so its old jobs must not pile up.
        await manager.delete_old_jobs(nb_hours=1, queue=_MAINTENANCE_QUEUE)

    @app.periodic(cron="0 * * * *")
    @app.task(
        name=_BACKUP_TASK, queue=_MAINTENANCE_QUEUE, queueing_lock=_BACKUP_TASK
    )
    def check_backup_age(timestamp: int) -> None:
        del timestamp
        check_backup()

    @app.periodic(cron="30 * * * *")
    @app.task(
        name=_UPLOADS_TASK,
        queue=_MAINTENANCE_QUEUE,
        queueing_lock=_UPLOADS_TASK,
    )
    def remove_idle_uploads(timestamp: int) -> None:
        del timestamp
        remove_uploads()

    return app
