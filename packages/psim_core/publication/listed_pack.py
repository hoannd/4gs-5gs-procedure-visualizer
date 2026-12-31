"""A pack with what the viewers see of it, for the people of the Studio."""

from collections.abc import Mapping
from dataclasses import dataclass

from psim_core.model import EvidenceIndex
from psim_core.model.audit import Caller
from psim_core.model.catalog import CatalogedPack, Trace
from psim_core.model.errors import NotFoundError
from psim_core.model.evidence_pack import IndexedPack
from psim_core.policy.trace_access import can_view_trace
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


@dataclass(frozen=True, slots=True)
class ListedPack:
    """A pack of the catalog, and its line in the index of the viewers."""

    pack: CatalogedPack
    trace_id: str
    # None when the pack is withdrawn and its trace is purged.
    variant_key: str | None
    outcome: str | None
    label: str | None = None
    is_default: bool = False


class PackLister:
    """Join the catalog with one state of the index of the viewers."""

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        index: EvidenceIndex | None,
        caller: Caller,
    ) -> None:
        """Take the catalog, the index and the person who asks."""
        self._entries = entries
        self._caller = caller
        self._shown: Mapping[str, tuple[str, IndexedPack]] = {
            item.pack_id: (key, item)
            for key, variant in (index.variants.items() if index else ())
            for item in variant.packs
        }
        self._defaults = {
            item.default for item in (index.variants.values() if index else ())
        }

    def describe(
        self, trace: Trace, packs: list[CatalogedPack]
    ) -> list[ListedPack]:
        """Return the packs of one trace that the person may know.

        Each viewer knows the published packs, so everybody may know them.
        """
        is_visible = can_view_trace(self._entries, trace, self._caller)
        return [
            self._describe(trace.trace_id, pack)
            for pack in packs
            if is_visible or pack.pack_id in self._shown
        ]

    def _describe(self, trace_id: str, pack: CatalogedPack) -> ListedPack:
        if pack.pack_id in self._shown:
            variant_key, line = self._shown[pack.pack_id]
            return ListedPack(
                pack=pack,
                trace_id=trace_id,
                variant_key=variant_key,
                outcome=line.outcome,
                label=line.label,
                is_default=pack.pack_id in self._defaults,
            )
        try:
            instance = self._entries.retrieve_instance(pack.instance_id)
        except NotFoundError:
            return ListedPack(pack, trace_id, variant_key=None, outcome=None)
        return ListedPack(
            pack, trace_id, instance.variant_key, instance.outcome
        )
