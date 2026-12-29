"""Cache keys of S1 to S3 (table C1-2).

The keys of the other stages exist already: `manifest_id` for S4,
`correlation_rev` for S5 and `detection_rev` for S6. S7 to S9 have the
identifiers of their entities.
"""

from typing import Self

from psim_core.model.contract import Contract, NonEmptyTuple
from psim_core.model.decode_manifest import (
    DeclaredNASSecurity,
    DecodeInputs,
    EngineRev,
    NASDecipherVersion,
    WiresharkVersion,
)
from psim_core.model.identifiers import (
    ConfigRev,
    KeyId,
    SHA256Hex,
    TraceId,
    compute_json_rev,
)
from psim_core.model.vocabulary import KeyKind


class CapturedFile(Contract):
    """One uploaded file and the place where it was captured."""

    capture_point: str
    sha256: SHA256Hex
    clock_offset_ns: int


class IngestInputs(Contract):
    """All inputs that change the merged trace."""

    files: NonEmptyTuple[CapturedFile]
    user_plane_filter: str

    def list_files(self) -> tuple[CapturedFile, ...]:
        """Return the files in the order in which S1 merges them (C.2.2)."""
        return tuple(
            sorted(
                self.files,
                key=lambda file: (
                    file.capture_point,
                    file.sha256,
                    file.clock_offset_ns,
                ),
            )
        )

    def compute_key(self) -> str:
        """Return the key of S1. The order of the upload does not count."""
        ordered = self.model_copy(update={"files": self.list_files()})
        return compute_json_rev(ordered.model_dump(mode="json"))


class ProbeInputs(Contract):
    """All inputs that change the Probe report."""

    trace_id: TraceId
    wireshark: WiresharkVersion
    # Key logs only. The other keys have no effect on S2.
    key_ids: tuple[KeyId, ...]
    rules_rev: ConfigRev
    engine_rev: EngineRev

    def compute_key(self) -> str:
        """Return the key of S2."""
        return _compute_key(self)

    @classmethod
    def from_decode_inputs(cls, inputs: DecodeInputs, rules_rev: str) -> Self:
        """Return the inputs of the report that belongs to a manifest."""
        return cls(
            trace_id=inputs.trace_id,
            wireshark=inputs.tools.wireshark,
            key_ids=tuple(
                key.key_id
                for key in inputs.keys
                if key.kind is KeyKind.TLS_KEYLOG
            ),
            rules_rev=rules_rev,
            engine_rev=inputs.tools.engine_rev,
        )


class DecipherInputs(Contract):
    """The part of a Decode Manifest that changes the derived trace.

    Two manifests with the same key share one derived trace, for example when
    only an adapter or the Topology Map is different.
    """

    trace_id: TraceId
    key_ids: tuple[KeyId, ...]
    nas_declared: tuple[DeclaredNASSecurity, ...]
    nas_decipher: NASDecipherVersion
    # The code of S3 opens the messages with a null algorithm itself.
    engine_rev: EngineRev

    @classmethod
    def from_decode_inputs(cls, inputs: DecodeInputs) -> Self:
        """Take the part from the block `inputs` of a manifest."""
        return cls(
            trace_id=inputs.trace_id,
            key_ids=tuple(key.key_id for key in inputs.keys),
            nas_declared=inputs.nas_declared,
            nas_decipher=inputs.tools.nas_decipher,
            engine_rev=inputs.tools.engine_rev,
        )

    def compute_key(self) -> str:
        """Return the key of S3."""
        return _compute_key(self)


def _compute_key(inputs: ProbeInputs | DecipherInputs) -> str:
    # The order in which a person declares the keys does not count.
    ordered = inputs.model_copy(
        update={"key_ids": tuple(sorted(set(inputs.key_ids)))}
    )
    return compute_json_rev(ordered.model_dump(mode="json"))
