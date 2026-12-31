"""Queue what a reviewer decided about a binding set (SAD C.8.5)."""

from psim_core.model import DecodeManifest
from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.jobs import (
    ApproveDecision,
    DecisionRequest,
    JobId,
    JobRequest,
    Requester,
    ReturnDecision,
)
from psim_core.model.review import (
    ReviewPerson,
    check_comment,
    get_binding_set_object,
)
from psim_core.model.vocabulary import Stage
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.binding_set import (
    BindingSetReader,
    find_newest_pack,
    find_review,
)
from psim_core.publication.usecases.approve_pack_use_case import (
    ApprovalRequest,
    check_confirmations,
    check_request,
    check_review,
    is_closed,
)
from psim_core.publication.usecases.return_review_use_case import (
    check_open_review,
)


class QueueReviewDecisionUseCase:
    """Check a decision at once, and let S9 carry it out.

    Only the worker writes to the publish root. It checks everything again,
    because time goes by in the queue, and it writes the audit event. Here
    only a refusal makes an event.
    """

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
        self._reader = BindingSetReader(content, entries, artifacts)
        self._entries = entries
        self._guard = guard

    def execute(
        self,
        instance_id: str,
        decision: ReturnDecision | ApproveDecision,
        caller: Caller,
    ) -> JobId:
        """Return the job of S9.

        Raises:
            NotFoundError: The instance or the build does not exist, or the
                caller may not know that it exists.
            AccessDeniedError: No role of the caller allows it, or the
                custodian and the reviewer must be two people.
            StateError: The bindings do not wait for this decision.
            InputDataError: The decision is not complete.
        """
        manifest, requester = check_result(
            instance_id,
            lambda: self._entries.retrieve_instance_manifest(instance_id),
            caller,
            Action.APPROVE_PACK
            if isinstance(decision, ApproveDecision)
            else Action.RETURN_REVIEW,
            self._guard,
            self._entries,
        )
        trace_id = manifest.inputs.trace_id
        if isinstance(decision, ApproveDecision):
            self._check_approval(
                ApprovalRequest.from_decision(instance_id, decision),
                manifest,
                requester,
                caller,
            )
        else:
            check_comment(decision.comment)
            check_open_review(self._entries, instance_id, decision.content_rev)
        return self._jobs.enqueue(
            JobRequest(
                stage=Stage.PUBLISH,
                trace_id=trace_id,
                instance_id=instance_id,
                decision=DecisionRequest(
                    decision=decision, requester=requester
                ),
            )
        )

    def _check_approval(
        self,
        request: ApprovalRequest,
        manifest: DecodeManifest,
        requester: Requester,
        caller: Caller,
    ) -> None:
        trace_id = manifest.inputs.trace_id
        trace = self._entries.retrieve_trace(trace_id)
        if check_request(request, trace) is not None:
            check_result(
                request.instance_id,
                lambda: manifest,
                caller,
                Action.CHOOSE_RAW_PROFILE,
                self._guard,
                self._entries,
            )
        key = (request.instance_id, request.content_rev)
        pack = find_newest_pack(self._entries.retrieve_packs(trace_id), *key)
        if is_closed(pack, request):
            return
        review = check_review(find_review(self._entries, *key), pack)
        self._guard.check_two_people(
            requester,
            review.prepared_by,
            review.decided_by or ReviewPerson.from_requester(requester),
            get_binding_set_object(*key),
        )
        check_confirmations(
            self._reader.read(manifest, *key), request.confirmed_steps
        )
