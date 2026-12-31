"""List the packs, with what the viewers see of them (SAD B7-3)."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from psim_core.model import EvidenceIndex
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.catalog import CatalogedPack
from psim_core.model.evidence_pack import IndexedPack
from psim_core.model.paging import Page, PageRequest, cut_page
from psim_core.model.vocabulary import AuditObjectKind, PackStatus
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import can_view_trace
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.publication_pointers import PublicationPointers

_PACK_LIST: Final = AuditObject(
    kind=AuditObjectKind.SYSTEM, object_id="pack_list"
)


@dataclass(frozen=True, slots=True)
class PackQuery:
    """Which packs a person wants. None means that it does not count."""

    trace_id: str | None = None
    status: PackStatus | None = None


@dataclass(frozen=True, slots=True)
class ListedPack:
    """A pack of the catalog, and its line in the index of the viewers."""

    pack: CatalogedPack
    trace_id: str
    label: str | None = None
    is_default: bool = False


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
        index = self._pointers.read_index()
        shown = _map_packs(index)
        defaults = {
            item.default for item in (index.variants.values() if index else ())
        }
        found: list[ListedPack] = []
        for trace in self._entries.retrieve_traces():
            if query.trace_id not in {None, trace.trace_id}:
                continue
            is_visible = can_view_trace(self._entries, trace, caller)
            for pack in self._entries.retrieve_packs(trace.trace_id):
                line = shown.get(pack.pack_id)
                if query.status not in {None, pack.status} or not (
                    is_visible or line
                ):
                    continue
                found.append(
                    ListedPack(
                        pack=pack,
                        trace_id=trace.trace_id,
                        label=line.label if line else None,
                        is_default=pack.pack_id in defaults,
                    )
                )
        found.sort(
            key=lambda item: (item.pack.approved_at, item.pack.pack_id),
            reverse=True,
        )
        return cut_page(found, lambda item: item.pack.pack_id, page)


def _map_packs(index: EvidenceIndex | None) -> Mapping[str, IndexedPack]:
    if index is None:
        return {}
    return {
        item.pack_id: item
        for variant in index.variants.values()
        for item in variant.packs
    }
