"""Make a copy of the published files for a computer without a network.

SAD-PSIM-001, B.7.4 and C.9.5: only pseudonymized packs may leave.
"""

import json
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final

from psim_core.model import EvidenceIndex, EvidencePack
from psim_core.model.access import Action
from psim_core.model.artifact_paths import (
    PACK_FILE,
    get_published_pack_directory,
)
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.model.publication import CurrentPublication
from psim_core.model.scenario import ScenarioIndex
from psim_core.model.spec_entry import SpecEntry, SpecIndex
from psim_core.model.vocabulary import AuditObjectKind, PrivacyProfile
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.publication.evidence_index import choose_packs
from psim_core.publication.pack_builder import check_pack_files
from psim_core.publication.ports.for_writing_portable_copies import (
    ForWritingPortableCopies,
)
from psim_core.publication.publication_pointers import (
    PUBLISH_ROOT,
    PublicationPointers,
)

_CONFIG_FILE: Final = PurePosixPath("config.json")
_STATIC: Final = PurePosixPath("static")
_INDEX_FILE: Final = "index.json"

type _SiteFile = tuple[PurePosixPath, bytes]


@dataclass(frozen=True, slots=True)
class PortableCopy:
    """What the copy has."""

    content_rev: str
    pack_ids: tuple[str, ...]


class ExportPacksUseCase:
    """Write the active content and the published packs into one file."""

    def __init__(
        self,
        content: ForRetrievingContent,
        artifacts: ForStoringArtifacts,
        copies: ForWritingPortableCopies,
        guard: AccessGuard,
    ) -> None:
        """Take the publish root, the place of the copy and the policy."""
        self._guard = guard
        self._content = content
        self._artifacts = artifacts
        self._copies = copies
        self._pointers = PublicationPointers(artifacts)

    def execute(
        self,
        pack_ids: Iterable[str],
        caller: Caller,
        *,
        has_spec_ies: bool = True,
    ) -> PortableCopy:
        """Check each pack, and write the copy.

        Args:
            pack_ids: The packs of the copy. Without a name, it has all
                packs that no newer one has replaced.
            caller: Who asks.
            has_spec_ies: Without them, a Spec Entry has only the name of
                the message and its place in the spec (table D5-8).

        Raises:
            AccessDeniedError: No role of the caller allows it.
            NotFoundError: Nothing is published, or a pack or a file of the
                content does not exist.
            InputDataError: A pack has real values, or a newer one has
                replaced it.
            ConflictError: The files of a pack do not have their hashes.
        """
        requester = self._guard.check(
            caller,
            Action.EXPORT_PACKS,
            AuditObject(kind=AuditObjectKind.SYSTEM, object_id="publish"),
        )
        # Nobody may withdraw a pack while the copy reads it.
        with self._artifacts.lock(PUBLISH_ROOT):
            index = self._pointers.read_index()
            current = self._pointers.read_current()
            if index is None or current is None:
                raise NotFoundError("nothing is published yet")
            chosen = choose_packs(index, frozenset(pack_ids))
            packs = [
                pack for item in chosen.variants.values() for pack in item.packs
            ]
            for pack in packs:
                _check_profile(pack.pack_id, pack.privacy_profile)
            ids = tuple(pack.pack_id for pack in packs)
            # First: nobody can take back a file that left the server.
            self._guard.record(
                requester,
                Action.EXPORT_PACKS,
                AuditObject(
                    kind=AuditObjectKind.CONTENT, object_id=current.content_rev
                ),
                details={
                    "packs": ",".join(ids),
                    "has_spec_ies": has_spec_ies,
                },
            )
            self._copies.write(
                self._list_files(
                    current, chosen, ids, has_spec_ies=has_spec_ies
                )
            )
        return PortableCopy(current.content_rev, ids)

    def _list_files(
        self,
        current: CurrentPublication,
        index: EvidenceIndex,
        pack_ids: Iterable[str],
        *,
        has_spec_ies: bool,
    ) -> Iterator[_SiteFile]:
        yield _CONFIG_FILE, _build_config(has_spec_ies=has_spec_ies)
        yield _STATIC / "current.json", current.to_json()
        yield _STATIC / "evidence" / _INDEX_FILE, index.to_json()
        for pack_id in pack_ids:
            yield from self._list_pack_files(pack_id)
        yield from self._list_scenario_files(current.content_rev)
        yield from self._list_spec_files(
            current.content_rev, has_ies=has_spec_ies
        )

    def _list_pack_files(self, pack_id: str) -> Iterator[_SiteFile]:
        place = self._artifacts.retrieve_directory(
            get_published_pack_directory(pack_id)
        )
        files = {
            PurePosixPath(path.relative_to(place).as_posix()): path.read_bytes()
            for path in sorted(place.rglob("*"))
            if path.is_file()
        }
        summary_file = files.pop(PurePosixPath(PACK_FILE), None)
        if summary_file is None:
            raise NotFoundError(f"{pack_id} has no file {PACK_FILE}")
        summary = EvidencePack.from_json(summary_file)
        # The index is a second copy of this value.
        _check_profile(pack_id, summary.privacy_profile)
        check_pack_files(summary, files)
        target = _STATIC / "evidence" / pack_id
        yield target / PACK_FILE, summary_file
        for path, data in files.items():
            yield target / path, data

    def _list_scenario_files(self, content_rev: str) -> Iterator[_SiteFile]:
        source = PurePosixPath("scenario")
        target = _STATIC / source / content_rev
        data = self._content.retrieve(content_rev, source / _INDEX_FILE)
        yield target / _INDEX_FILE, data
        for item in ScenarioIndex.from_json(data).variants:
            yield (
                target / item.path,
                self._content.retrieve(content_rev, source / item.path),
            )

    def _list_spec_files(
        self, content_rev: str, *, has_ies: bool
    ) -> Iterator[_SiteFile]:
        source = PurePosixPath("spec")
        target = _STATIC / source / content_rev
        data = self._content.retrieve(content_rev, source / _INDEX_FILE)
        yield target / _INDEX_FILE, data
        for item in SpecIndex.from_json(data).entries:
            entry = self._content.retrieve(content_rev, source / item.path)
            if not has_ies:
                entry = (
                    SpecEntry.from_json(entry)
                    .model_copy(update={"ies": ()})
                    .to_json()
                )
            yield target / item.path, entry


def _check_profile(pack_id: str, profile: PrivacyProfile) -> None:
    if profile is not PrivacyProfile.PSEUDONYMIZED:
        raise InputDataError(
            f"{pack_id} has real values, so it cannot leave the server"
        )


def _build_config(*, has_spec_ies: bool) -> bytes:
    config = {
        "static_root": "static/",
        "spec_details": "full" if has_spec_ies else "reference",
    }
    return json.dumps(config, indent=2).encode()
