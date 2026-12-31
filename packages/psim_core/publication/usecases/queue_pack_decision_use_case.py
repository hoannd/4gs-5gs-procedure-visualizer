"""Queue what a reviewer decided about a pack (SAD C.8.6)."""

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller, check_reason
from psim_core.model.errors import NotFoundError
from psim_core.model.jobs import (
    DecisionRequest,
    DefaultDecision,
    JobId,
    JobRequest,
    PublishDecision,
    Requester,
    WithdrawDecision,
)
from psim_core.model.vocabulary import AuditObjectKind, Stage
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.evidence_index import set_default
from psim_core.publication.publication_pointers import PublicationPointers
from psim_core.publication.usecases.publish_pack_use_case import (
    check_label,
    check_publishable,
)


class QueuePackDecisionUseCase:
    """Check a decision at once, and let S9 carry it out.

    As for a review, the worker checks it again and writes the audit event.
    """

    def __init__(
        self,
        jobs: ForQueueingJobs,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
    ) -> None:
        """Take the queue, the stores and the policy."""
        self._jobs = jobs
        self._entries = entries
        self._pointers = PublicationPointers(artifacts)
        self._guard = guard

    def execute(
        self,
        decision: PublishDecision | WithdrawDecision | DefaultDecision,
        caller: Caller,
    ) -> JobId:
        """Return the job of S9.

        Raises:
            NotFoundError: The pack does not exist, or the caller may not know
                that it exists. Or it is not published.
            AccessDeniedError: No role of the caller allows it.
            StateError: The status of the pack does not allow it.
            InputDataError: A text is not allowed, or the pack has real
                values.
        """
        pack_id = decision.pack_id
        requester = self._check(decision, caller)
        return self._jobs.enqueue(
            JobRequest(
                stage=Stage.PUBLISH,
                trace_id=self._entries.retrieve_pack_trace(pack_id),
                instance_id=self._entries.retrieve_pack(pack_id).instance_id,
                decision=DecisionRequest(
                    decision=decision, requester=requester
                ),
            )
        )

    def _check(
        self,
        decision: PublishDecision | WithdrawDecision | DefaultDecision,
        caller: Caller,
    ) -> Requester:
        pack_id = decision.pack_id
        match decision:
            case PublishDecision():
                return self._check_publication(decision, caller)
            case WithdrawDecision():
                requester = self._check_pack(
                    pack_id, Action.WITHDRAW_PACK, caller
                )
                check_reason(decision.reason)
                return requester
            case DefaultDecision():
                requester = self._check_pack(
                    pack_id, Action.SET_DEFAULT_PACK, caller
                )
                index = self._pointers.read_index()
                if index is None:
                    raise NotFoundError(f"{pack_id} is not published")
                set_default(index, pack_id)
                return requester

    def _check_pack(
        self, pack_id: str, action: Action, caller: Caller
    ) -> Requester:
        # No trace: it can be gone, and each viewer knows the pack.
        return self._guard.check(
            caller,
            action,
            AuditObject(kind=AuditObjectKind.PACK, object_id=pack_id),
        )

    def _check_publication(
        self, decision: PublishDecision, caller: Caller
    ) -> Requester:
        _, requester = check_result(
            decision.pack_id,
            lambda: self._entries.retrieve_manifest(
                self._entries.retrieve_pack(decision.pack_id).manifest_id
            ),
            caller,
            Action.PUBLISH_PACK,
            self._guard,
            self._entries,
        )
        check_label(decision.label)
        if decision.label is not None:
            # S9 looks for the values of the trace, but the queue keeps the
            # text before that.
            check_reason(decision.label, "label")
        check_publishable(self._entries.retrieve_pack(decision.pack_id))
        return requester
