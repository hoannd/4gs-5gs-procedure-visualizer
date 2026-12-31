"""Stage S9, second part: publish an approved Evidence Pack."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final, Self

from psim_core.model import DecodeManifest, EvidencePack
from psim_core.model.access import Action
from psim_core.model.artifact_paths import (
    PACK_FILE,
    get_pack_directory,
    get_published_pack_directory,
    get_spec_directory,
)
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.catalog import CatalogedPack
from psim_core.model.errors import ConflictError, InputDataError, StateError
from psim_core.model.jobs import PublishDecision, Requester
from psim_core.model.scenario import ScenarioIndex
from psim_core.model.vocabulary import (
    AuditObjectKind,
    PackStatus,
    PrivacyProfile,
    ReviewStatus,
)
from psim_core.pipeline.stage_result import StageResult
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.binding_set import BindingSetReader
from psim_core.publication.evidence_index import add_pack, add_variants
from psim_core.publication.pack_builder import check_pack_files
from psim_core.publication.pack_files import write_pack_files
from psim_core.publication.pack_history import (
    find_published_pack,
    find_replaced_pack,
    store_binding_status,
)
from psim_core.publication.pack_privacy import PackPrivacy, check_texts
from psim_core.publication.publication_pointers import (
    PUBLISH_ROOT,
    PublicationPointers,
)

_SCENARIO: Final = PurePosixPath("scenario")
_LABEL_LENGTH_MAX: Final = 80
_OPEN: Final = frozenset({PackStatus.APPROVED, PackStatus.PUBLISHED})


@dataclass(frozen=True, slots=True)
class PublicationRequest:
    """How the viewers see an approved pack."""

    pack_id: str
    # Text for the list of the packs of the variant. All viewers see it.
    label: str | None = None
    # Show this pack first, also when the variant has another good pack.
    make_default: bool = False

    @classmethod
    def from_decision(cls, decision: PublishDecision) -> Self:
        """Take the publication out of a job."""
        return cls(decision.pack_id, decision.label, decision.make_default)


class PublishPackUseCase:
    """Copy an approved pack to the publish root, and move the pointers.

    Each step can run again. So a publication that stopped in the middle
    continues with the same command.
    """

    def __init__(
        self,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
        privacy: PackPrivacy,
    ) -> None:
        """Take the ports that the stage needs."""
        self._content = content
        self._entries = entries
        self._artifacts = artifacts
        self._guard = guard
        self._privacy = privacy
        self._reader = BindingSetReader(content, entries, artifacts)
        self._pointers = PublicationPointers(artifacts)

    def execute(
        self, request: PublicationRequest, caller: Caller
    ) -> StageResult:
        """Publish a pack that a reviewer approved.

        The active content changes only with the first publication.

        Returns:
            The `pack_id`.

        Raises:
            NotFoundError: There is no such pack, because nobody approved the
                bindings, or the caller may not know that it exists.
            AccessDeniedError: No role of the caller allows it.
            StateError: The pack is withdrawn or superseded.
            InputDataError: The label is too long or has a real value, or the
                pack or the publish root has real values.
            ConflictError: A file of the pack changed after its approval, or
                a newer pack of the same run is published.
        """
        pack_id = request.pack_id
        access = check_result(
            pack_id,
            lambda: self._entries.retrieve_manifest(
                self._entries.retrieve_pack(pack_id).manifest_id
            ),
            caller,
            Action.PUBLISH_PACK,
            self._guard,
            self._entries,
        )
        check_label(request.label)
        with self._artifacts.lock(PUBLISH_ROOT):
            pack = self._entries.retrieve_pack(pack_id)
            check_publishable(pack)
            self._check_publish_root()
            packs = self._entries.retrieve_packs(
                access.manifest.inputs.trace_id
            )
            replaced = find_replaced_pack(self._entries, pack)
            self._check_replaced(pack, replaced, packs)
            if request.label is not None:
                self._check_label_values(
                    request.label, pack, access.manifest, packs
                )
            # The viewers see the pack before its event is in the log.
            self._guard.claim_reviewer(access.requester)
            self._publish(pack, replaced, request, access.requester)
        return StageResult(pack_id, pack.status is PackStatus.PUBLISHED)

    def _check_publish_root(self) -> None:
        """Refuse to go on next to a raw pack of an older version."""
        index = self._pointers.read_index()
        raw = [
            pack.pack_id
            for variant in (index.variants.values() if index else ())
            for pack in variant.packs
            if pack.privacy_profile is PrivacyProfile.RAW
        ]
        if raw:
            raise InputDataError(
                "the viewers can still read packs with real values; run "
                f"`psim pack withdraw` for {', '.join(raw)}"
            )

    def _check_label_values(
        self,
        label: str,
        pack: CatalogedPack,
        manifest: DecodeManifest,
        packs: Sequence[CatalogedPack],
    ) -> None:
        # The approval did not see the label, which arrives here.
        material = self._reader.read(
            manifest, pack.instance_id, pack.content_rev
        )
        scanner = self._privacy.filter_messages(
            manifest.inputs.trace_id,
            packs,
            material.instance,
            material.details,
            pack.privacy_profile,
        ).scanner
        check_texts(scanner, {"label": label})

    def _check_replaced(
        self,
        pack: CatalogedPack,
        replaced: CatalogedPack | None,
        packs: Sequence[CatalogedPack],
    ) -> None:
        # `pack.json` names the older pack, and it cannot change any more.
        others = [item for item in packs if item.pack_id != pack.pack_id]
        visible = find_published_pack(
            self._entries,
            others,
            self._entries.retrieve_instance(pack.instance_id),
        )
        if visible is not None and (
            replaced is None or visible != replaced.pack_id
        ):
            raise ConflictError(
                f"{visible} of the same run was published after the approval "
                f"of {pack.pack_id}; return the review and approve it again"
            )

    def _publish(
        self,
        pack: CatalogedPack,
        replaced: CatalogedPack | None,
        request: PublicationRequest,
        requester: Requester,
    ) -> None:
        """Do the steps of figure B7-2, the pointers last."""
        if not self._artifacts.exists(get_spec_directory(pack.content_rev)):
            raise InputDataError(
                f"the specs of {pack.content_rev} are not built"
            )
        source = get_pack_directory(pack.pack_id)
        target = get_published_pack_directory(pack.pack_id)
        summary, files = self._read_pack(source)
        # All viewers can read the publish root (SAD C.9.3).
        if summary.privacy_profile is not PrivacyProfile.PSEUDONYMIZED:
            raise _build_raw_error(pack.pack_id)
        with self._artifacts.store_directory(target) as staged:
            write_pack_files(staged, files)
        if self._read_pack(target) != (summary, files):
            raise ConflictError(
                f"the publish root has another pack with the ID {pack.pack_id}"
            )
        is_changed = self._move_pointers(summary, replaced, request)
        # Before the status, so a run that continues cannot lose the event.
        if is_changed or pack.status is not PackStatus.PUBLISHED:
            self._guard.record(
                requester,
                Action.PUBLISH_PACK,
                AuditObject(kind=AuditObjectKind.PACK, object_id=pack.pack_id),
                details={"make_default": request.make_default},
            )
        self._entries.store_pack_status(pack.pack_id, PackStatus.PUBLISHED)
        store_binding_status(self._entries, pack, ReviewStatus.PUBLISHED)
        if replaced is None:
            return
        self._entries.store_pack_status(replaced.pack_id, PackStatus.SUPERSEDED)
        store_binding_status(self._entries, replaced, ReviewStatus.SUPERSEDED)

    def _read_pack(
        self, directory: PurePosixPath
    ) -> tuple[EvidencePack, dict[PurePosixPath, bytes]]:
        """Return `pack.json` and all files, after a check of the hashes."""
        place = self._artifacts.retrieve_directory(directory)
        files = {
            PurePosixPath(path.relative_to(place).as_posix()): path.read_bytes()
            for path in place.rglob("*")
            if path.is_file()
        }
        summary = EvidencePack.from_json(
            self._artifacts.retrieve(directory / PACK_FILE)
        )
        others = dict(files)
        del others[PurePosixPath(PACK_FILE)]
        check_pack_files(summary, others)
        return summary, files

    def _move_pointers(
        self,
        pack: EvidencePack,
        replaced: CatalogedPack | None,
        request: PublicationRequest,
    ) -> bool:
        """Show the pack. Return False when the viewers see it already."""
        scenarios = ScenarioIndex.from_json(
            self._content.retrieve(pack.content_rev, _SCENARIO / "index.json")
        )
        index = add_pack(
            add_variants(
                self._pointers.read_index(),
                (item.variant for item in scenarios.variants),
            ),
            pack,
            replaced.pack_id if replaced else None,
            label=request.label,
            make_default=request.make_default,
        )
        # A pack of an older build must not bring back the older content.
        current = self._pointers.read_current()
        return self._pointers.move(
            index, current.content_rev if current else pack.content_rev
        )


def _build_raw_error(pack_id: str) -> InputDataError:
    return InputDataError(
        f"{pack_id} has real values, so it is not published; "
        "a new review of its bindings makes a new pack"
    )


def check_publishable(pack: CatalogedPack) -> None:
    """Refuse a pack that nobody may publish.

    Raises:
        StateError: The pack is withdrawn or superseded.
        InputDataError: The pack has real values.
    """
    if pack.status not in _OPEN:
        raise StateError(f"{pack.pack_id} is {pack.status}, not approved")
    if pack.privacy_profile is not PrivacyProfile.PSEUDONYMIZED:
        raise _build_raw_error(pack.pack_id)


def check_label(label: str | None) -> None:
    """Refuse a label that is empty or too long.

    Raises:
        InputDataError: The length of the label is wrong.
    """
    if label is not None and not (
        label.strip() and len(label) <= _LABEL_LENGTH_MAX
    ):
        raise InputDataError(
            f"write a label of 1 to {_LABEL_LENGTH_MAX} characters"
        )
