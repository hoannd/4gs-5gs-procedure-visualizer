"""Cancel a job that did not start."""

from typing import Final

from psim_core.intake.job_permission import check_job, get_job_object
from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.errors import ConflictError
from psim_core.model.jobs import Job, JobId
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)

_EVENT: Final = "cancel_job"
# Who may decide something may also take the decision back.
_DECISIONS: Final = {
    "return": Action.RETURN_REVIEW,
    "approve": Action.APPROVE_PACK,
    "publish": Action.PUBLISH_PACK,
    "withdraw": Action.WITHDRAW_PACK,
    "default": Action.SET_DEFAULT_PACK,
}


class CancelJobUseCase:
    """Take a job out of the queue."""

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

    def execute(self, job_id: JobId, caller: Caller) -> Job:
        """Return the cancelled job.

        Raises:
            NotFoundError: The job does not exist, or the caller may not know
                that it exists.
            AccessDeniedError: No role of the caller allows it.
            ConflictError: The job started already.
        """
        job = self._jobs.retrieve(job_id)
        request = job.request.decision
        action = (
            _DECISIONS[request.decision.kind]
            if request
            else Action.RUN_PIPELINE
        )
        requester = check_job(job, caller, action, self._guard, self._entries)
        if not self._jobs.cancel(job_id):
            raise ConflictError(f"job {job_id} started already")
        self._guard.record(requester, _EVENT, get_job_object(job))
        return self._jobs.retrieve(job_id)
