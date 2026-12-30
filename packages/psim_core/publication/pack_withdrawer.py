"""The steps that take a pack out of the publish root (SAD C.8.6)."""

from collections.abc import Callable
from dataclasses import dataclass

from psim_core.model import EvidencePack
from psim_core.model.artifact_paths import (
    PACK_FILE,
    get_pack_directory,
    get_published_pack_directory,
)
from psim_core.model.catalog import CatalogedPack
from psim_core.model.errors import InputDataError
from psim_core.model.vocabulary import PackStatus, ReviewStatus
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.evidence_index import find_variant, remove_pack
from psim_core.publication.pack_history import (
    find_replaced_pack,
    store_binding_status,
)
from psim_core.publication.publication_pointers import (
    PUBLISH_ROOT,
    PublicationPointers,
)


@dataclass(frozen=True, slots=True)
class PackWithdrawal:
    """What the readers see after a withdrawal."""

    pack_id: str
    variant: str
    # The pack that the variant shows now, or None.
    default: str | None
    was_cached: bool


class PackWithdrawer:
    """Remove a pack from the index, then its files, then change the catalog.

    The copy in the Evidence Store stays. Each step can run again, so a
    withdrawal that stopped in the middle continues with the same command.
    """

    def __init__(
        self, entries: ForStoringCatalogEntries, artifacts: ForStoringArtifacts
    ) -> None:
        """Take the catalog and the store with the publish root."""
        self._entries = entries
        self._artifacts = artifacts
        self._pointers = PublicationPointers(artifacts)

    def withdraw(
        self, pack_id: str, record: Callable[[CatalogedPack], None]
    ) -> PackWithdrawal:
        """Withdraw one pack.

        The older pack that it had replaced is the published one again.

        Args:
            pack_id: The pack.
            record: Writes the event for the audit log. It runs before the
                first change, and not for a pack that is withdrawn already.

        Raises:
            NotFoundError: The catalog does not know the pack.
            InputDataError: The pack was never published.
        """
        with self._artifacts.lock(PUBLISH_ROOT):
            pack = self._entries.retrieve_pack(pack_id)
            is_visible = self._is_visible(pack_id)
            if pack.status is PackStatus.APPROVED and not is_visible:
                raise InputDataError(f"{pack_id} is not published")
            was_cached = pack.status is PackStatus.WITHDRAWN and not is_visible
            if not was_cached:
                record(pack)
                self._withdraw(pack)
            # The instance can be gone with its trace.
            variant = EvidencePack.from_json(
                self._artifacts.retrieve(
                    get_pack_directory(pack_id) / PACK_FILE
                )
            ).variant
            index = self._pointers.read_index()
            packs = index.variants.get(variant) if index else None
        return PackWithdrawal(
            pack_id=pack_id,
            variant=variant,
            default=packs.default if packs else None,
            was_cached=was_cached,
        )

    def _is_visible(self, pack_id: str) -> bool:
        index = self._pointers.read_index()
        return (
            index is not None and find_variant(index, pack_id) is not None
        ) or self._artifacts.exists(get_published_pack_directory(pack_id))

    def _withdraw(self, pack: CatalogedPack) -> None:
        # A pack that is superseded has a newer one, which stays.
        returning = (
            find_replaced_pack(self._entries, pack)
            if pack.status in {PackStatus.APPROVED, PackStatus.PUBLISHED}
            else None
        )
        index = self._pointers.read_index()
        current = self._pointers.read_current()
        if index is not None:
            changed = remove_pack(
                index, pack.pack_id, returning.pack_id if returning else None
            )
            self._pointers.move(
                changed,
                current.content_rev if current else pack.content_rev,
            )
        # No pointer names the files now.
        self._artifacts.remove(get_published_pack_directory(pack.pack_id))
        if returning is not None:
            store_binding_status(
                self._entries, returning, ReviewStatus.PUBLISHED
            )
            self._entries.store_pack_status(
                returning.pack_id, PackStatus.PUBLISHED
            )
        # The bindings have no status of their own for a withdrawal.
        store_binding_status(self._entries, pack, ReviewStatus.SUPERSEDED)
        self._entries.store_pack_status(pack.pack_id, PackStatus.WITHDRAWN)
