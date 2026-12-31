"""List the binding sets in one state of the review (SAD E.5.6)."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.catalog import ProcedureInstance
from psim_core.model.paging import Page, PageRequest, cut_page
from psim_core.model.review import BindingReview, BindingSetId
from psim_core.model.vocabulary import AuditObjectKind, ReviewState
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import can_view_trace
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.binding_set import find_steps_to_confirm

_REVIEW_LIST: Final = AuditObject(
    kind=AuditObjectKind.SYSTEM, object_id="review_list"
)


@dataclass(frozen=True, slots=True)
class ListedReview:
    """A review, and what a reviewer wants to know before opening it."""

    review: BindingReview
    instance: ProcedureInstance
    trace_id: str
    # Step to the reason, for the steps that need a confirmation.
    steps_to_confirm: Mapping[str, str]


class ListReviewsUseCase:
    """Return the reviews of the traces that a person may see."""

    def __init__(
        self, entries: ForStoringCatalogEntries, guard: AccessGuard
    ) -> None:
        """Take the catalog and the policy."""
        self._entries = entries
        self._guard = guard

    def execute(
        self, state: ReviewState, page: PageRequest, caller: Caller
    ) -> Page[ListedReview]:
        """Return one page, the review that waits longest first.

        Raises:
            AccessDeniedError: No role of the caller works with traces.
            InputDataError: The cursor does not fit.
        """
        self._guard.check(caller, Action.LIST_TRACES, _REVIEW_LIST)
        found = [
            self._describe(review)
            for review in self._entries.retrieve_reviews(state)
            if can_view_trace(
                self._entries,
                self._entries.retrieve_trace(self._find_trace(review)),
                caller,
            )
        ]
        return cut_page(
            found,
            lambda item: str(
                BindingSetId(item.review.instance_id, item.review.content_rev)
            ),
            page,
        )

    def _find_trace(self, review: BindingReview) -> str:
        return self._entries.retrieve_instance_manifest(
            review.instance_id
        ).inputs.trace_id

    def _describe(self, review: BindingReview) -> ListedReview:
        return ListedReview(
            review=review,
            instance=self._entries.retrieve_instance(review.instance_id),
            trace_id=self._find_trace(review),
            steps_to_confirm=find_steps_to_confirm(
                self._entries.retrieve_bindings(
                    review.instance_id, review.content_rev
                )
            ),
        )
