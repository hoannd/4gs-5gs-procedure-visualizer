"""Queue S7 for one Procedure Instance."""

from pathlib import PurePosixPath

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.jobs import CONTENT_PARAMETER, JobId, JobRequest
from psim_core.model.vocabulary import AuditObjectKind, Stage
from psim_core.pipeline.active_content import read_active_content
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class QueueBindingUseCase:
    """Start S7 for the variant of an instance. S8 follows."""

    def __init__(
        self,
        jobs: ForQueueingJobs,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
    ) -> None:
        """Take the queue, the stores and the policy."""
        self._jobs = jobs
        self._content = content
        self._entries = entries
        self._artifacts = artifacts
        self._guard = guard

    def execute(
        self, instance_id: str, content_rev: str | None, caller: Caller
    ) -> JobId:
        """Return the job of S7.

        Args:
            instance_id: The instance.
            content_rev: The build of the content. None means the build that
                the viewers see now.
            caller: Who asks.

        Raises:
            NotFoundError: The instance or the build does not exist, or the
                caller may not know that it exists. Or the build does not
                have the variant.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: The viewers see no content yet, so the caller must
                name a build.
        """
        manifest, requester = check_result(
            instance_id,
            lambda: self._entries.retrieve_instance_manifest(instance_id),
            caller,
            Action.RUN_PIPELINE,
            self._guard,
            self._entries,
        )
        content_rev = content_rev or read_active_content(self._artifacts)
        variant = self._entries.retrieve_instance(instance_id).variant_key
        # The worker would find it too, but only after a time in the queue.
        self._content.retrieve(
            content_rev, PurePosixPath("scenario") / f"{variant}.json"
        )
        request = JobRequest(
            stage=Stage.BIND,
            trace_id=manifest.inputs.trace_id,
            instance_id=instance_id,
            parameters={CONTENT_PARAMETER: content_rev},
        )
        self._guard.record(
            requester,
            Action.RUN_PIPELINE,
            AuditObject(kind=AuditObjectKind.INSTANCE, object_id=instance_id),
            details={"stage": Stage.BIND.value, "content_rev": content_rev},
        )
        return self._jobs.enqueue(request)
