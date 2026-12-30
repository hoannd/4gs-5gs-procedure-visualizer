"""Stage S9: approve, close and publish the Evidence Pack of an instance."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final

from psim_core.model import (
    Binding,
    DecodeManifest,
    EvidencePack,
    MessageDetail,
    MessageKey,
    Trace,
)
from psim_core.model.artifact_paths import (
    PACK_FILE,
    get_message_detail_path,
    get_pack_directory,
    get_published_pack_directory,
    get_spec_directory,
)
from psim_core.model.catalog import CatalogedPack, ProcedureInstance
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.evidence_pack import ROLE_CONFLICT
from psim_core.model.identifiers import (
    parse_message_key,
    parse_run_counter,
    shorten_trace_id,
)
from psim_core.model.publication import check_committed
from psim_core.model.scenario import (
    BuiltVariant,
    MessageStep,
    ScenarioIndex,
)
from psim_core.model.vocabulary import (
    BindingMethod,
    PackStatus,
    PrivacyProfile,
    ReviewStatus,
    TraceClass,
)
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.evidence_index import add_pack, add_variants
from psim_core.publication.pack_builder import (
    PackContents,
    build_pack_files,
    check_pack_files,
)
from psim_core.publication.pack_history import (
    find_replaced_pack,
    store_binding_status,
)
from psim_core.publication.pack_privacy import PackPrivacy, check_texts
from psim_core.publication.publication_pointers import (
    PUBLISH_ROOT,
    PublicationPointers,
)

_SCENARIO: Final = PurePosixPath("scenario")
_PACK_VERSION: Final = 1
_LABEL_LENGTH_MAX: Final = 80
# The reviewer confirms each binding with one of these (table C8-2).
_WEAK_METHODS: Final = frozenset(
    {
        BindingMethod.TYPED_FIRST,
        BindingMethod.TYPED_WEAK,
        BindingMethod.POSITIONAL,
        BindingMethod.WINDOW,
        BindingMethod.MANUAL,
    }
)
_OPEN: Final = frozenset({PackStatus.APPROVED, PackStatus.PUBLISHED})


@dataclass(frozen=True, slots=True)
class PublicationRequest:
    """What a person approves: one instance with one build of the content."""

    instance_id: str
    content_rev: str
    prepared_by: str
    approved_by: str
    # The steps with a weak binding or a conflict of roles that the person
    # looked at.
    confirmed_steps: frozenset[str] = frozenset()
    # Text for the list of the packs of the variant. All viewers see it.
    label: str | None = None
    # Show this pack first, also when the variant has another good pack.
    make_default: bool = False


class PublishPackUseCase:
    """Make the pack, copy it to the publish root, and move the pointers.

    Each step can run again. So a publication that stopped in the middle
    continues with the same command.
    """

    def __init__(
        self,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        time: ForReadingTime,
        privacy: PackPrivacy,
    ) -> None:
        """Take the ports that the stage needs."""
        self._content = content
        self._entries = entries
        self._artifacts = artifacts
        self._time = time
        self._privacy = privacy
        self._pointers = PublicationPointers(artifacts)

    def execute(self, request: PublicationRequest) -> StageResult:
        """Publish the bindings that S7 made.

        The active content changes only with the first publication.

        Returns:
            The `pack_id`.

        Raises:
            NotFoundError: The instance or the build does not exist.
            InputDataError: The trace is from a real network, a stage before
                this one is not complete, or a weak binding or a conflict of
                roles is not confirmed. Or a real value would be in the pack
                or in the label, or the publish root still has a raw pack.
            ConflictError: A file of the pack changed after its approval.
        """
        with self._artifacts.lock(PUBLISH_ROOT):
            return self._execute(request)

    def _execute(self, request: PublicationRequest) -> StageResult:
        manifest = self._entries.retrieve_instance_manifest(request.instance_id)
        trace = self._entries.retrieve_trace(manifest.inputs.trace_id)
        _check_request(request, trace)
        self._check_publish_root()
        packs = self._entries.retrieve_packs(trace.trace_id)
        pack = _find_pack(packs, request)
        was_cached = pack is not None and pack.status is PackStatus.PUBLISHED
        if pack is None:
            pack = self._close_pack(request, manifest, trace, packs)
        elif request.label is not None:
            self._check_new_label(request, manifest, packs)
        self._publish(pack, request)
        return StageResult(pack.pack_id, was_cached)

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

    def _check_new_label(
        self,
        request: PublicationRequest,
        manifest: DecodeManifest,
        packs: Sequence[CatalogedPack],
    ) -> None:
        instance = self._entries.retrieve_instance(request.instance_id)
        variant = self._read_variant(request.content_rev, instance.variant_key)
        bindings = self._read_bindings(request, _map_steps(variant))
        scanner = self._privacy.filter_messages(
            manifest.inputs.trace_id,
            packs,
            instance,
            self._read_details(manifest, bindings),
        ).scanner
        check_texts(scanner, {"label": request.label})

    def _close_pack(
        self,
        request: PublicationRequest,
        manifest: DecodeManifest,
        trace: Trace,
        packs: Sequence[CatalogedPack],
    ) -> CatalogedPack:
        instance = self._entries.retrieve_instance(request.instance_id)
        variant = self._read_variant(request.content_rev, instance.variant_key)
        steps = _map_steps(variant)
        bindings = self._read_bindings(request, steps)
        _check_confirmations(bindings, request.confirmed_steps)
        filtered = self._privacy.filter_messages(
            trace.trace_id,
            packs,
            instance,
            self._read_details(manifest, bindings),
        )
        roles = _find_roles(steps, bindings, filtered.details)
        check_texts(filtered.scanner, _list_texts(request, bindings, roles))
        approved = [
            binding.model_copy(
                update={
                    "review_status": ReviewStatus.APPROVED,
                    "reviewed_by": request.approved_by,
                }
            )
            for binding in bindings
        ]
        numbers = [parse_run_counter(item.pack_id)[1] for item in packs]
        pack = CatalogedPack(
            pack_id=f"ep-{shorten_trace_id(trace.trace_id)}"
            f"-{max(numbers, default=0) + 1}",
            instance_id=request.instance_id,
            content_rev=request.content_rev,
            manifest_id=manifest.manifest_id,
            schema_version=_PACK_VERSION,
            privacy_profile=PrivacyProfile.PSEUDONYMIZED,
            status=PackStatus.APPROVED,
            supersedes=self._find_older_pack(packs, instance),
            prepared_by=request.prepared_by,
            approved_by=request.approved_by,
            approved_at=self._time.read(),
        )
        files = build_pack_files(
            pack,
            PackContents(
                trace=trace,
                instance=instance,
                roles=roles,
                bindings=approved,
                details=filtered.details,
            ),
        )
        directory = get_pack_directory(pack.pack_id)
        # The catalog does not know this ID. A published pack with the ID
        # means that the catalog lost its rows, and the pack must stay.
        if self._artifacts.exists(get_published_pack_directory(pack.pack_id)):
            raise ConflictError(
                f"{pack.pack_id} is published, but the catalog does not know it"
            )
        # Without a published pack it is the rest of a run that stopped.
        self._artifacts.remove(directory)
        with self._artifacts.store_directory(directory) as staged:
            _write_files(staged, files)
        self._entries.store_bindings(approved)
        self._entries.store_pack(pack)
        return pack

    def _read_variant(self, content_rev: str, key: str) -> BuiltVariant:
        return BuiltVariant.from_json(
            self._content.retrieve(content_rev, _SCENARIO / f"{key}.json")
        )

    def _read_bindings(
        self, request: PublicationRequest, steps: Mapping[str, MessageStep]
    ) -> list[Binding]:
        bindings = {
            item.step_id: item
            for item in self._entries.retrieve_bindings(
                request.instance_id, request.content_rev
            )
        }
        if bindings.keys() != steps.keys():
            raise InputDataError(
                f"{request.instance_id} is not bound to {request.content_rev}"
                ", run `psim bind`"
            )
        return [bindings[step_id] for step_id in steps]

    def _read_details(
        self, manifest: DecodeManifest, bindings: Sequence[Binding]
    ) -> dict[MessageKey, MessageDetail]:
        details: dict[MessageKey, MessageDetail] = {}
        waiting = [key for item in bindings for key in item.message_keys]
        while waiting:
            key = waiting.pop()
            if key in details:
                continue
            path = get_message_detail_path(
                manifest.inputs.trace_id, manifest.manifest_id, key
            )
            try:
                data = self._artifacts.retrieve(path)
            except NotFoundError:
                raise InputDataError(
                    f"message {key} has no detail, run `psim detail`"
                ) from None
            details[key] = MessageDetail.from_json(data)
            parent = details[key].parent
            if parent is not None:
                waiting.append(parent)
        return {
            key: details[key] for key in sorted(details, key=parse_message_key)
        }

    def _find_older_pack(
        self, packs: Sequence[CatalogedPack], instance: ProcedureInstance
    ) -> str | None:
        """Return the published pack that the new one takes the place of."""
        for pack in reversed(packs):
            if pack.status is not PackStatus.PUBLISHED:
                continue
            other = self._entries.retrieve_instance(pack.instance_id)
            # A trace can have two runs of one variant. Each has its pack.
            if (other.variant_key, other.t_start) == (
                instance.variant_key,
                instance.t_start,
            ):
                return pack.pack_id
        return None

    def _publish(
        self, pack: CatalogedPack, request: PublicationRequest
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
            raise InputDataError(
                f"{pack.pack_id} has real values, so it is not published; "
                "bind another build of the content for a new pack"
            )
        with self._artifacts.store_directory(target) as staged:
            _write_files(staged, files)
        if self._read_pack(target) != (summary, files):
            raise ConflictError(
                f"the publish root has another pack with the ID {pack.pack_id}"
            )
        replaced = find_replaced_pack(self._entries, pack)
        self._move_pointers(summary, replaced, request)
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
    ) -> None:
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
        self._pointers.move(
            index, current.content_rev if current else pack.content_rev
        )


def _check_request(request: PublicationRequest, trace: Trace) -> None:
    if trace.trace_class is not TraceClass.LAB:
        raise InputDataError(
            "the trace is from a real network, and this release publishes "
            "only packs of lab traces"
        )
    check_committed(request.content_rev)
    if request.label is not None and not (
        request.label.strip() and len(request.label) <= _LABEL_LENGTH_MAX
    ):
        raise InputDataError(
            f"write a label of 1 to {_LABEL_LENGTH_MAX} characters"
        )
    for role, name in (
        ("prepared", request.prepared_by),
        ("approved", request.approved_by),
    ):
        if not name.strip():
            raise InputDataError(f"name the person who {role} the pack")


def _find_pack(
    packs: Sequence[CatalogedPack], request: PublicationRequest
) -> CatalogedPack | None:
    for pack in packs:
        if (pack.instance_id, pack.content_rev) != (
            request.instance_id,
            request.content_rev,
        ):
            continue
        if pack.status not in _OPEN:
            raise InputDataError(
                f"these bindings are in {pack.pack_id}, which is {pack.status}"
            )
        return pack
    return None


def _map_steps(variant: BuiltVariant) -> dict[str, MessageStep]:
    return {
        f"{variant.variant}/{screen.key}/{step.id}": step
        for screen in variant.screens
        for step in screen.steps
        if isinstance(step, MessageStep)
    }


def _check_confirmations(
    bindings: Sequence[Binding], confirmed: frozenset[str]
) -> None:
    unknown = confirmed - {item.step_id for item in bindings}
    if unknown:
        raise InputDataError(f"no such step: {', '.join(sorted(unknown))}")
    missing = [
        f"{item.step_id} ({item.reason if has_conflict else item.method})"
        for item in bindings
        if (
            (has_conflict := (item.reason or "").startswith(ROLE_CONFLICT))
            or item.method in _WEAK_METHODS
        )
        and item.step_id not in confirmed
    ]
    if missing:
        raise InputDataError(
            "look at these steps with a weak binding or a conflict of "
            "roles, and confirm them: "
            f"{', '.join(missing)}"
        )


def _find_roles(
    steps: Mapping[str, MessageStep],
    bindings: Sequence[Binding],
    details: Mapping[MessageKey, MessageDetail],
) -> dict[str, str]:
    """Return the node of the trace for each lifeline (Z.2.4)."""
    roles: dict[str, str] = {}
    for binding in bindings:
        step = steps[binding.step_id]
        if not binding.message_keys or (step.match and step.match.via):
            continue
        summary = details[binding.message_keys[0]].summary
        for lifeline, node in (
            (step.from_, summary.src_node),
            (step.to, summary.dst_node),
        ):
            if node is not None:
                roles.setdefault(lifeline, node)
    return dict(sorted(roles.items()))


def _list_texts(
    request: PublicationRequest,
    bindings: Sequence[Binding],
    roles: Mapping[str, str],
) -> dict[str, str | None]:
    """Return the texts of a pack that are not in its messages."""
    return {
        "label": request.label,
        "prepared by": request.prepared_by,
        "approved by": request.approved_by,
        **{f"node of {role}": node for role, node in roles.items()},
        **{f"reason of {item.step_id}": item.reason for item in bindings},
    }


def _write_files(directory: Path, files: Mapping[PurePosixPath, bytes]) -> None:
    for path, data in files.items():
        place = directory / path
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_bytes(data)
