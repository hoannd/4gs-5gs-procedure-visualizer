"""Send the bindings of an instance to the reviewer (SAD C.8.5)."""

from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.errors import StateError
from psim_core.model.publication import check_committed
from psim_core.model.review import (
    BindingReview,
    ReviewPerson,
    get_binding_set_object,
)
from psim_core.model.vocabulary import PackStatus, ReviewState
from psim_core.pipeline.stage_result import StageResult
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_reading_time import ForReadingTime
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
from psim_core.publication.pack_history import reopen_bindings


class SubmitReviewUseCase:
    """Start a review. The person who sends the bindings prepared them."""

    def __init__(
        self,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
        time: ForReadingTime,
    ) -> None:
        """Take the stores, the policy and the clock."""
        self._reader = BindingSetReader(content, entries, artifacts)
        self._entries = entries
        self._guard = guard
        self._time = time

    def execute(
        self, instance_id: str, content_rev: str, caller: Caller
    ) -> StageResult:
        """Send the bindings, for the first time or again.

        The bindings of a pack that was withdrawn can be sent again too. The
        new approval makes a new pack.

        Returns:
            The `instance_id`.

        Raises:
            NotFoundError: The instance or the build does not exist, or the
                caller may not know that it exists.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: The build has no commit.
            StateError: S7 or S8 did not run, or the bindings are approved
                already.
            ConflictError: Somebody else changed the review.
        """
        manifest, requester = check_result(
            instance_id,
            lambda: self._entries.retrieve_instance_manifest(instance_id),
            caller,
            Action.SUBMIT_REVIEW,
            self._guard,
            self._entries,
        )
        check_committed(content_rev)
        # The reviewer cannot run a stage that is missing.
        self._reader.read(manifest, instance_id, content_rev)
        known = find_review(self._entries, instance_id, content_rev)
        if known is not None and known.state is ReviewState.SUBMITTED:
            return StageResult(instance_id, was_cached=True)
        pack = find_newest_pack(
            self._entries.retrieve_packs(manifest.inputs.trace_id),
            instance_id,
            content_rev,
        )
        if pack is not None and pack.status is not PackStatus.WITHDRAWN:
            raise StateError(
                f"these bindings are in {pack.pack_id}, which is {pack.status}"
            )
        if known is not None and known.state is ReviewState.APPROVED:
            if pack is None:
                raise StateError(
                    "the approval of these bindings stopped before the end; "
                    "approve them again"
                )
            reopen_bindings(self._entries, instance_id, content_rev)
        review = BindingReview(
            instance_id=instance_id,
            content_rev=content_rev,
            state=ReviewState.SUBMITTED,
            prepared_by=ReviewPerson.from_requester(requester),
            submitted_at=self._time.read(),
        )
        # First, so a run that stops here and continues cannot lose the event.
        self._guard.record(
            requester,
            Action.SUBMIT_REVIEW,
            get_binding_set_object(instance_id, content_rev),
        )
        self._entries.store_review(review, known)
        return StageResult(instance_id, was_cached=False)
