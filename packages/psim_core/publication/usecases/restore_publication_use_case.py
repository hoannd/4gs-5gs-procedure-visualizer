"""Build the publish root of a restored server again (figure G2-2)."""

from collections.abc import Mapping

from psim_core.model import EvidenceIndex
from psim_core.model.artifact_paths import (
    get_pack_directory,
    get_published_pack_directory,
    get_scenario_directory,
    get_spec_directory,
)
from psim_core.model.backup import SavedPublication
from psim_core.model.catalog import CatalogedPack
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.evidence_pack import IndexedPack
from psim_core.model.vocabulary import PackStatus, PrivacyProfile
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.evidence_index import (
    add_variants,
    find_variant,
    remove_pack,
)
from psim_core.publication.pack_files import (
    read_pack_files,
    write_pack_files,
)
from psim_core.publication.publication_pointers import (
    PUBLISH_ROOT,
    PublicationPointers,
)

_WERE_PUBLISHED = frozenset({PackStatus.PUBLISHED, PackStatus.SUPERSEDED})


class RestorePublicationUseCase:
    """Show the viewers what they saw at the time of the backup.

    The builds of the content are not in a backup. The installation of the
    release put them there, or the operator copied them from its bundle.
    """

    def __init__(
        self, entries: ForStoringCatalogEntries, artifacts: ForStoringArtifacts
    ) -> None:
        """Take the restored catalog and the store of the packs."""
        self._entries = entries
        self._artifacts = artifacts
        self._pointers = PublicationPointers(artifacts)

    def execute(self, saved: SavedPublication | None) -> tuple[str, ...]:
        """Copy the packs, and move the pointers.

        A pack with a fault stays away from the viewers. After a repair, a
        second run shows it again.

        Returns:
            What the viewers do not see, and why.
        """
        with self._artifacts.lock(PUBLISH_ROOT):
            packs = self._map_packs()
            faults: list[str] = []
            if saved is not None:
                index = saved.index
                for item in _list_items(index):
                    try:
                        self._restore_pack(item, packs.get(item.pack_id))
                    except (
                        ConflictError,
                        InputDataError,
                        NotFoundError,
                    ) as err:
                        index = remove_pack(index, item.pack_id, None)
                        faults.append(
                            f"the viewers do not see {item.pack_id}: {err}"
                        )
                self._move_pointers(index, saved.current.content_rev, faults)
            faults.extend(
                f"{pack_id} is published in the database, but the viewers did "
                "not see it at the time of the backup; publish or withdraw it"
                for pack_id, pack in packs.items()
                if pack.status is PackStatus.PUBLISHED
                and (
                    saved is None or find_variant(saved.index, pack_id) is None
                )
            )
        return tuple(faults)

    def _map_packs(self) -> Mapping[str, CatalogedPack]:
        return {
            pack.pack_id: pack
            for trace in self._entries.retrieve_traces()
            for pack in self._entries.retrieve_packs(trace.trace_id)
        }

    def _restore_pack(
        self, item: IndexedPack, pack: CatalogedPack | None
    ) -> None:
        self._check_content(item.content_rev)
        target = get_published_pack_directory(item.pack_id)
        if pack is None:
            # It came with the content of a release and not from this server.
            if not self._artifacts.exists(target):
                raise NotFoundError(
                    "it is neither in the database nor in the content of "
                    "this release"
                )
            return
        if pack.status not in _WERE_PUBLISHED:
            raise ConflictError(f"it is {pack.status} in the database")
        summary, files = read_pack_files(
            self._artifacts, get_pack_directory(item.pack_id)
        )
        # All viewers can read the publish root (SAD C.9.3).
        if summary.privacy_profile is not PrivacyProfile.PSEUDONYMIZED:
            raise InputDataError("it has real values")
        with self._artifacts.store_directory(target) as staged:
            write_pack_files(staged, files)

    def _check_content(self, content_rev: str) -> None:
        for directory in (
            get_scenario_directory(content_rev),
            get_spec_directory(content_rev),
        ):
            if not self._artifacts.exists(directory):
                raise NotFoundError(
                    f"copy the build {content_rev} of the content from the "
                    f"bundle of its release, {directory} is missing"
                )

    def _move_pointers(
        self, index: EvidenceIndex, content_rev: str, faults: list[str]
    ) -> None:
        old_index = self._pointers.read_index()
        old = self._pointers.read_current()
        try:
            self._check_content(content_rev)
        except NotFoundError as err:
            if old is None:
                raise
            faults.append(
                f"the viewers see the content {old.content_rev}: {err}"
            )
            content_rev = old.content_rev
        if old_index is not None:
            # The content of a newer release can have more variants.
            index = add_variants(index, old_index.variants)
            if index.variants == old_index.variants:
                index = max(index, old_index, key=lambda item: item.version)
            elif index.version <= old_index.version:
                index = index.model_copy(
                    update={"version": old_index.version + 1}
                )
        self._pointers.move(index, content_rev)


def _list_items(index: EvidenceIndex) -> list[IndexedPack]:
    return [
        item for content in index.variants.values() for item in content.packs
    ]
