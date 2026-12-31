"""Port to the job queue."""

from collections.abc import Sequence
from typing import Protocol

from psim_core.model.jobs import Job, JobId, JobRequest


class ForQueueingJobs(Protocol):
    """Queue the stages of the pipeline and follow them (C.1.2).

    Two jobs of the same trace never run at the same time.
    """

    def enqueue(self, request: JobRequest) -> JobId:
        """Add a job. It runs after the older jobs of the same trace."""
        ...

    def retrieve(self, job_id: JobId) -> Job:
        """Return a job and its state.

        Raises:
            NotFoundError: The queue does not have this job.
        """
        ...

    def retrieve_trace_jobs(self, trace_id: str) -> Sequence[Job]:
        """Return the jobs of S2 to S9 for a trace, the oldest one first."""
        ...

    def retrieve_open_ingests(self) -> Sequence[Job]:
        """Return the jobs of S1 that wait or run."""
        ...

    def retrieve_by_key(self, subject: str, key: str) -> Job | None:
        """Return the job that a person asked for with this key, if any."""
        ...

    def remove(self, job_id: JobId) -> None:
        """Delete a job that ended. A missing job is not an error.

        Raises:
            ConflictError: The job waits or runs.
        """
        ...

    def cancel(self, job_id: JobId) -> bool:
        """Cancel a job that did not start. Return False when it started."""
        ...

    def has_worker(self) -> bool:
        """Tell whether a worker gave a sign of life a short time ago."""
        ...
