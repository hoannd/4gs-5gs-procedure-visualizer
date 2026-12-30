"""Queue a new run of S6 on the same messages."""

from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.jobs import CORRELATION_PARAMETER, JobId, JobRequest
from psim_core.model.vocabulary import Stage
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import (
    check_manifest,
    get_manifest_object,
)
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class QueueDetectionUseCase:
    """Start S6 again, for example after a change of its rules."""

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

    def execute(self, manifest_id: str, caller: Caller) -> JobId:
        """Return the job of S6.

        Raises:
            NotFoundError: The manifest does not exist, or the caller may not
                know that it exists. Or S5 is not complete.
            AccessDeniedError: No role of the caller allows it.
        """
        manifest, requester = check_manifest(
            manifest_id, caller, Action.RUN_PIPELINE, self._guard, self._entries
        )
        correlation = self._entries.retrieve_current_correlation(manifest_id)
        request = JobRequest(
            stage=Stage.DETECT,
            trace_id=manifest.inputs.trace_id,
            parameters={CORRELATION_PARAMETER: correlation.correlation_rev},
        )
        self._guard.record(
            requester,
            Action.RUN_PIPELINE,
            get_manifest_object(manifest_id),
            details={"stage": Stage.DETECT.value},
        )
        return self._jobs.enqueue(request)
