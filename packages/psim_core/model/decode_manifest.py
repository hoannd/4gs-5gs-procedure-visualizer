"""Decode Manifest: all inputs that change a decoding result (Z.2.2)."""

from collections.abc import Mapping
from typing import Annotated, Final, Self

from pydantic import Field, JsonValue, model_validator

from psim_core.model.contract import Contract, FirstVersion, Omittable
from psim_core.model.identifiers import (
    ConfigRev,
    KeyId,
    ManifestId,
    PrefixedSHA256,
    SHA256Hex,
    TraceId,
    check_content_id,
    compute_json_rev,
)
from psim_core.model.vocabulary import KeyKind, TraceClass

EngineRev = Annotated[int, Field(ge=1)]
# Add 1 when a change of the code of S2 to S4 changes their results (B.5.6).
DECODING_ENGINE_REV: Final = 11


class WiresharkVersion(Contract):
    """Pinned version of the dissectors."""

    version: str
    source_sha256: SHA256Hex


class NASDecipherVersion(Contract):
    """Pinned versions of the tool that deciphers NAS."""

    version: str
    pycrate: str
    cryptomobile: str


class DecodeTools(Contract):
    """Versions of all programs that change the result."""

    wireshark: WiresharkVersion
    nas_decipher: NASDecipherVersion
    engine_rev: EngineRev


class DissectionProfile(Contract):
    """Profile of the dissectors, with each preference that is not default."""

    hash: PrefixedSHA256
    preferences: Mapping[str, str]
    decode_as: tuple[str, ...]


class KeyReference(Contract):
    """A key that the decoding used. The value of the key is never here."""

    key_id: KeyId
    kind: KeyKind
    scope: Mapping[str, JsonValue]


def build_key_log_scope(trace_id: str) -> dict[str, JsonValue]:
    """Return the scope of a key log: the connections of one trace."""
    return {"trace": trace_id}


class DeclaredNASSecurity(Contract):
    """Algorithms that the Trace Custodian declared by hand (C.3.2)."""

    context: str
    ciphering: str
    integrity: Omittable[str] = None


class DecodeInputs(Contract):
    """Block `inputs`, the only source of `manifest_id`."""

    trace_id: TraceId
    trace_class: TraceClass
    tools: DecodeTools
    profile: DissectionProfile
    user_plane_filter: str
    keys: tuple[KeyReference, ...]
    nas_declared: tuple[DeclaredNASSecurity, ...]
    adapter_rev: ConfigRev
    topology_rev: ConfigRev


class DecodeManifest(Contract):
    """The file `manifest.json`. It has inputs only, no result (AD-20)."""

    schema_version: FirstVersion
    manifest_id: ManifestId
    inputs: DecodeInputs

    @classmethod
    def from_inputs(cls, inputs: DecodeInputs) -> Self:
        """Calculate the ID and build the manifest."""
        return cls(
            schema_version=1,
            manifest_id=compute_manifest_id(inputs),
            inputs=inputs,
        )

    @model_validator(mode="after")
    def _check_id(self) -> Self:
        check_content_id(self.manifest_id, compute_manifest_id(self.inputs))
        return self


def compute_manifest_id(inputs: DecodeInputs) -> str:
    """Return the cache key of S4, known before the stage runs."""
    return f"mf-{compute_json_rev(inputs.model_dump(mode='json'))}"
