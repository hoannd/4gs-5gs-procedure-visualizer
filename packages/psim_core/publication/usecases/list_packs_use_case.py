"""List the packs, with what the viewers see of them (SAD B7-3)."""

from dataclasses import dataclass
from typing import Final

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.paging import Page, PageRequest, cut_page
from psim_core.model.vocabulary import AuditObjectKind, PackStatus
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.listed_pack import ListedPack, PackLister
from psim_core.publication.publication_pointers import PublicationPointers

_PACK_LIST: Final = AuditObject(
    kind=AuditObjectKind.SYSTEM, object_id="pack_list"
)


@dataclass(frozen=True, slots=True)
class PackQuery:
    """Which packs a person wants. None means that it does not count."""

    trace_id: str | None = None
    status: PackStatus | None = None


class ListPacksUseCase:
    """Return the packs of the traces that a person may see.

    Each viewer knows the published packs, so they are in the list too.
    """

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
    ) -> None:
        """Take the catalog, the store with the publish root and the policy."""
        self._entries = entries
        self._pointers = PublicationPointers(artifacts)
        self._guard = guard

    def execute(
        self, query: PackQuery, page: PageRequest, caller: Caller
    ) -> Page[ListedPack]:
        """Return one page, the pack with the last approval first.

        Raises:
            AccessDeniedError: No role of the caller works with packs.
            InputDataError: The cursor does not fit.
        """
        self._guard.check(caller, Action.LIST_TRACES, _PACK_LIST)
        lister = PackLister(self._entries, self._pointers.read_index(), caller)
        found: list[ListedPack] = []
        for trace in self._entries.retrieve_traces():
            if query.trace_id not in {None, trace.trace_id}:
                continue
            packs = [
                pack
                for pack in self._entries.retrieve_packs(trace.trace_id)
                if query.status in {None, pack.status}
            ]
            if packs:
                found += lister.describe(trace, packs)
        found.sort(
            key=lambda item: (item.pack.approved_at, item.pack.pack_id),
            reverse=True,
        )
        return cut_page(found, lambda item: item.pack.pack_id, page)
