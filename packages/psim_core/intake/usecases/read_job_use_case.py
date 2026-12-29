"""Show a job and its outcome."""

from typing import NamedTuple

from psim_core.intake.job_permission import check_job
from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.errors import NotFoundError
from psim_core.model.jobs import Job, JobId, JobOutcome
from psim_core.model.vocabulary import JobState
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class JobDetails(NamedTuple):
    """A job, and what it gave when it is over."""

    job: Job
    outcome: JobOutcome | None


class ReadJobUseCase:
    """Return a job to a person who may see its trace."""

    def __init__(
        self,
        jobs: ForQueueingJobs,
        entries: ForStoringCatalogEntries,
        guard: AccessGuard,
    ) -> None:
        """Take the queue, the catalog and the policy."""
        self._jobs = jobs
        self._entries = entries
        self._guard = guard

    def execute(self, job_id: JobId, caller: Caller) -> JobDetails:
        """Return the job and its outcome.

        Raises:
            NotFoundError: The job does not exist, or the caller may not know
                that it exists.
            AccessDeniedError: No role of the caller allows it.
        """
        job = self._jobs.retrieve(job_id)
        check_job(job, caller, Action.VIEW_TRACE, self._guard, self._entries)
        # A job that waits for a new try has the error of the last one.
        if job.state not in {JobState.SUCCEEDED, JobState.FAILED}:
            return JobDetails(job, None)
        try:
            return JobDetails(job, self._entries.retrieve_job_outcome(job_id))
        except NotFoundError:
            return JobDetails(job, None)
