"""Files of one Evidence Pack (SAD C.8.6 and Z.2.4)."""

import hashlib
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from psim_core.model import (
    Binding,
    BindingsDocument,
    EvidencePack,
    MessageDetail,
    MessageKey,
    ProcedureInstance,
    Trace,
)
from psim_core.model.artifact_paths import (
    BINDINGS_FILE,
    PACK_FILE,
    PACK_MESSAGES_DIRECTORY,
)
from psim_core.model.catalog import CatalogedPack
from psim_core.model.errors import ConflictError, InputDataError
from psim_core.model.evidence_pack import (
    BindingCounts,
    PackBinding,
    PackFile,
)
from psim_core.model.identifiers import shorten_trace_id
from psim_core.model.vocabulary import BindingState


@dataclass(frozen=True, slots=True)
class PackContents:
    """What goes into a pack, next to its row in the catalog."""

    trace: Trace
    instance: ProcedureInstance
    roles: Mapping[str, str]
    # In the order of the steps of the scenario.
    bindings: Sequence[Binding]
    # The bound messages and the messages around them.
    details: Mapping[MessageKey, MessageDetail]
    # The version that decoded them.
    wireshark: str
    # The name that the pack shows for each server of a TLS connection.
    server_names: Mapping[str, str] = field(default_factory=dict)


def build_pack_files(
    pack: CatalogedPack, contents: PackContents
) -> dict[PurePosixPath, bytes]:
    """Return the files of a pack by their place in its directory.

    Raises:
        InputDataError: A message did not go through the privacy filter with
            the profile of the pack.
    """
    document = BindingsDocument(
        schema_version=1,
        pack_id=pack.pack_id,
        roles=dict(contents.roles),
        bindings=tuple(
            _build_pack_binding(item, contents.server_names)
            for item in contents.bindings
        ),
    )
    files = {PurePosixPath(BINDINGS_FILE): document.to_json()}
    for key, detail in contents.details.items():
        mark = detail.privacy
        if mark is None or mark.profile is not pack.privacy_profile:
            raise InputDataError(f"message {key} is not {pack.privacy_profile}")
        path = PurePosixPath(PACK_MESSAGES_DIRECTORY, f"{key}.json")
        files[path] = detail.to_json()
    states = Counter(item.state for item in contents.bindings)
    summary = EvidencePack(
        schema_version=1,
        pack_id=pack.pack_id,
        variant=contents.instance.variant_key,
        instance_id=pack.instance_id,
        outcome=contents.instance.outcome,
        content_rev=pack.content_rev,
        manifest_id=pack.manifest_id,
        wireshark=contents.wireshark,
        trace_id12=shorten_trace_id(contents.trace.trace_id),
        trace_class=contents.trace.trace_class,
        privacy_profile=pack.privacy_profile,
        # The file never changes, so it has the status of this moment. The
        # catalog and the index have the status of today.
        status=pack.status,
        supersedes=pack.supersedes,
        prepared_by=pack.prepared_by,
        approved_by=pack.approved_by,
        approved_at=pack.approved_at,
        counts=BindingCounts(
            BOUND=states[BindingState.BOUND],
            BOUND_MULTI=states[BindingState.BOUND_MULTI],
            CIPHERED=states[BindingState.CIPHERED],
            NO_PACKET=states[BindingState.NO_PACKET],
        ),
        files=tuple(
            PackFile(path=path.as_posix(), sha256=_hash(files[path]))
            for path in sorted(files)
        ),
    )
    files[PurePosixPath(PACK_FILE)] = summary.to_json()
    return files


def check_pack_files(
    summary: EvidencePack, files: Mapping[PurePosixPath, bytes]
) -> None:
    """Compare the files of a pack with the hashes in `pack.json`.

    Args:
        summary: The object of `pack.json`.
        files: The other files by their place in the directory.

    Raises:
        ConflictError: A file is missing, is new or has other bytes.
    """
    found = {path.as_posix(): _hash(data) for path, data in files.items()}
    expected = {item.path: item.sha256 for item in summary.files}
    if found != expected:
        raise ConflictError(
            f"the files of {summary.pack_id} do not have the hashes of "
            f"{PACK_FILE}"
        )


def _build_pack_binding(
    binding: Binding, server_names: Mapping[str, str]
) -> PackBinding:
    connections = tuple(
        item
        if item.server_name is None
        else item.model_copy(
            update={"server_name": server_names[item.server_name]}
        )
        for item in binding.hidden_connections
    )
    pack_binding = PackBinding(
        step=binding.step_id,
        state=binding.state,
        message_keys=binding.message_keys,
        decode_quality=binding.decode_quality,
        method=binding.method,
        confidence=binding.confidence,
        reason=binding.reason,
        alternatives=binding.alternatives,
        reviewed_by=binding.reviewed_by,
    )
    if not connections:
        return pack_binding
    return pack_binding.model_copy(update={"hidden_connections": connections})


def _hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
