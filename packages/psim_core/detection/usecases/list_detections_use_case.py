"""List the runs of S6 under a Decode Manifest."""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass

from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.catalog import CatalogedDetection
from psim_core.model.paging import Page, PageRequest, cut_page
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_manifest
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


@dataclass(frozen=True, slots=True)
class DetectionSummary:
    """One line of the list of the runs (E.5.1)."""

    entry: CatalogedDetection
    # Instances of the run, by variant. It includes those made by hand.
    variants: Mapping[str, int]


class ListDetectionsUseCase:
    """Return the runs, because a pack can point to an older one (AD-21)."""

    def __init__(
        self, entries: ForStoringCatalogEntries, guard: AccessGuard
    ) -> None:
        """Take the catalog and the policy."""
        self._entries = entries
        self._guard = guard

    def execute(
        self, manifest_id: str, page: PageRequest, caller: Caller
    ) -> Page[DetectionSummary]:
        """Return one page, the newest run first.

        Raises:
            NotFoundError: The manifest does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: The cursor does not fit.
        """
        check_manifest(
            manifest_id, caller, Action.VIEW_TRACE, self._guard, self._entries
        )
        found = cut_page(
            self._entries.retrieve_detections(manifest_id),
            lambda item: item.run.detection_rev,
            page,
        )
        return Page(
            [self._summarize(item) for item in found.items], found.next_cursor
        )

    def _summarize(self, entry: CatalogedDetection) -> DetectionSummary:
        counts = Counter(
            item.variant_key
            for item in self._entries.retrieve_instances(
                entry.run.detection_rev
            )
        )
        return DetectionSummary(entry, dict(sorted(counts.items())))
