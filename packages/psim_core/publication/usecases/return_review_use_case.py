"""Send the bindings of an instance back to the custodian (SAD C.8.5)."""

from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.errors import StateError
from psim_core.model.review import (
    BindingReview,
    ReviewPerson,
    check_comment,
    get_binding_set_object,
)
from psim_core.model.vocabulary import PackStatus, ReviewState
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.binding_set import find_newest_pack, find_review
from psim_core.publication.pack_history import reopen_bindings
from psim_core.publication.publication_pointers import PUBLISH_ROOT


def check_open_review(
    entries: ForStoringCatalogEntries, instance_id: str, content_rev: str
) -> BindingReview:
    """Return the review that a reviewer can end.

    Raises:
        StateError: Nobody sent the bindings, or the review is over.
    """
    review = find_review(entries, instance_id, content_rev)
    if review is None or review.state is ReviewState.RETURNED:
        raise StateError("these bindings do not wait for a review")
    return review


class ReturnReviewUseCase:
    """End a review without a pack, and say why.

    A pack that is approved but not published goes too: nobody can publish
    it after that.
    """

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
        time: ForReadingTime,
    ) -> None:
        """Take the stores, the policy and the clock."""
        self._entries = entries
        self._artifacts = artifacts
        self._guard = guard
        self._time = time

    def execute(
        self, instance_id: str, content_rev: str, comment: str, caller: Caller
    ) -> BindingReview:
        """Return the review with the comment of the reviewer.

        Raises:
            NotFoundError: The instance does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: The comment is not allowed.
            StateError: Nobody sent the bindings, or their pack is published.
            ConflictError: Somebody else changed the review.
        """
        manifest, requester = check_result(
            instance_id,
            lambda: self._entries.retrieve_instance_manifest(instance_id),
            caller,
            Action.RETURN_REVIEW,
            self._guard,
            self._entries,
        )
        text = check_comment(comment)
        # An approval or a publication cannot run at the same time.
        with self._artifacts.lock(PUBLISH_ROOT):
            known = check_open_review(self._entries, instance_id, content_rev)
            if known.state is ReviewState.APPROVED:
                self._drop_pack(
                    manifest.inputs.trace_id, instance_id, content_rev
                )
            review = BindingReview(
                instance_id=instance_id,
                content_rev=content_rev,
                state=ReviewState.RETURNED,
                prepared_by=known.prepared_by,
                submitted_at=known.submitted_at,
                decided_by=ReviewPerson.from_requester(requester),
                decided_at=self._time.read(),
                comment=text,
            )
            # First, so a run that stops here and continues cannot lose the
            # event.
            self._guard.record(
                requester,
                Action.RETURN_REVIEW,
                get_binding_set_object(instance_id, content_rev),
                reason=text,
            )
            self._entries.store_review(review, known)
        return review

    def _drop_pack(
        self, trace_id: str, instance_id: str, content_rev: str
    ) -> None:
        pack = find_newest_pack(
            self._entries.retrieve_packs(trace_id), instance_id, content_rev
        )
        if pack is not None:
            if pack.status in {PackStatus.PUBLISHED, PackStatus.SUPERSEDED}:
                raise StateError(
                    f"{pack.pack_id} is {pack.status}; withdraw it first"
                )
            # First, so that a run that stops here leaves no pack to publish.
            self._entries.store_pack_status(pack.pack_id, PackStatus.WITHDRAWN)
        reopen_bindings(self._entries, instance_id, content_rev)
