"""Records that the pipeline writes next to its results (Z.2.8)."""

from collections.abc import Mapping
from enum import StrEnum
from typing import Annotated, Self

from pydantic import AwareDatetime, ConfigDict, Field, model_validator

from psim_core.model.contract import (
    Contract,
    Count,
    FirstVersion,
    NonNegativeNumber,
    Omittable,
)
from psim_core.model.decode_manifest import EngineRev
from psim_core.model.identifiers import (
    ConfigRev,
    CorrelationRev,
    DetectionRev,
    ManifestId,
    MessageKey,
    PrefixedSHA256,
    check_content_id,
    compute_json_rev,
)


class RadioSystem(StrEnum):
    """System of a NAS security context."""

    EPS = "eps"
    FIVE_GS = "5gs"


class AlgorithmSource(StrEnum):
    """How the NAS algorithm is known."""

    SMC = "smc"
    DECLARED = "declared"
    VERIFIED = "verified"
    INFERRED = "inferred"


class TLSState(StrEnum):
    """State of a TLS connection before and after decryption."""

    DECRYPTABLE = "decryptable"
    NO_HANDSHAKE = "no_handshake"
    NO_SECRET = "no_secret"  # noqa: S105 - a state, not a secret
    FAILED = "failed"
    DECRYPTED = "decrypted"
    CLEARTEXT = "cleartext"


class TLSReason(StrEnum):
    """Why nobody can read a TLS connection (table E4-6)."""

    # The capture began when the connection was open already.
    NO_HANDSHAKE = "tls_no_handshake"
    # The trace has the start of the connection, but this message is lost.
    NO_CLIENT_HELLO = "tls_no_client_hello"
    NO_SECRET = "tls_no_secret"  # noqa: S105 - a reason, not a secret
    # The secrets are there, but the result has no message.
    VERIFY_FAILED = "tls_verify_failed"


class NASContextReport(Contract):
    """Result of one NAS security context."""

    context: str
    ue_ref: str
    rat: RadioSystem
    ciphering: str
    integrity: Omittable[str] = None
    source: AlgorithmSource
    key_id: str | None = None
    first_frame: Omittable[int] = None
    last_frame: Omittable[int] = None
    deciphered: Count
    ciphered: Count
    ciphered_reasons: Mapping[str, int] = Field(default_factory=dict)


class TLSActivity(Contract):
    """A time in which a TLS connection carried data, without a long pause."""

    first_ts: Count
    last_ts: Count
    # Frames with at least one record with data.
    frames: Count
    # The records with data and their bytes. An older report has neither.
    records: Omittable[Count] = None
    size: Omittable[Count] = None


class TLSConnectionReport(Contract):
    """Result of one TLS connection."""

    stream: int
    client: str
    server: str
    sni: Omittable[str] = None
    version: Omittable[str] = None
    state: TLSState
    reason: Omittable[TLSReason] = None
    # Interface of the messages that such a connection carries.
    interface: Omittable[str] = None
    activity: Omittable[tuple[TLSActivity, ...]] = None


class DerivedTrace(Contract):
    """The trace after S3. Its ID is calculated like `trace_id`."""

    id: PrefixedSHA256
    file: str


class DecodeQualityCounts(Contract):
    """Counts of the Index pass."""

    model_config = ConfigDict(extra="allow")
    __pydantic_extra__: dict[str, Count] = Field(init=False)

    frames: Count
    messages: Count
    malformed: Count


class DecipherReport(Contract):
    """The file `decipher-report.json`: the part of S3 in the Decode Report.

    The Decode Report needs the counts of S4. So S3 writes this file, and S4
    copies it into the Decode Report (ADR-PSIM-004).
    """

    schema_version: FirstVersion
    manifest_id: ManifestId
    nas: tuple[NASContextReport, ...]
    tls: tuple[TLSConnectionReport, ...]
    derived_trace: DerivedTrace


class DecodeReport(Contract):
    """The file `decode-report.json`: results of S2 to S4."""

    schema_version: FirstVersion
    manifest_id: ManifestId
    nas: tuple[NASContextReport, ...]
    tls: tuple[TLSConnectionReport, ...]
    derived_trace: DerivedTrace
    quality: DecodeQualityCounts

    @classmethod
    def from_parts(
        cls, deciphered: DecipherReport, quality: DecodeQualityCounts
    ) -> Self:
        """Join the result of S3 and the counts of S4."""
        return cls(
            schema_version=1,
            manifest_id=deciphered.manifest_id,
            nas=deciphered.nas,
            tls=deciphered.tls,
            derived_trace=deciphered.derived_trace,
            quality=quality,
        )


class RunRecord(Contract):
    """The file `run.json`. No comparison of two runs reads it."""

    schema_version: FirstVersion
    manifest_id: ManifestId
    created_at: AwareDatetime
    image: str
    stage_seconds: Mapping[str, NonNegativeNumber] = Field(default_factory=dict)


class ManualLink(Contract):
    """A link that the Trace Custodian made by hand."""

    message_key: MessageKey
    ue: Annotated[
        str,
        Field(
            description="A permanent identifier, or the key of a message "
            "that belongs to the UE"
        ),
    ]


class CorrelationInputs(Contract):
    """Block `inputs`, the only source of `correlation_rev`."""

    manifest_id: ManifestId
    link_rules_rev: ConfigRev
    engine_rev: EngineRev
    manual_links: tuple[ManualLink, ...]


class CorrelationCounts(Contract):
    """Quality of a correlation."""

    model_config = ConfigDict(extra="allow")
    __pydantic_extra__: dict[str, Count] = Field(init=False)

    contexts: Count
    orphan_messages: Count
    correlation_conflicts: Count


class CorrelationRun(Contract):
    """The file `correlation.json`: one correlation of a Message Index."""

    schema_version: FirstVersion
    correlation_rev: CorrelationRev
    inputs: CorrelationInputs
    quality: CorrelationCounts

    @classmethod
    def from_inputs(
        cls, inputs: CorrelationInputs, quality: CorrelationCounts
    ) -> Self:
        """Calculate the revision and build the record."""
        return cls(
            schema_version=1,
            correlation_rev=compute_correlation_rev(inputs),
            inputs=inputs,
            quality=quality,
        )

    @model_validator(mode="after")
    def _check_id(self) -> Self:
        check_content_id(
            self.correlation_rev, compute_correlation_rev(self.inputs)
        )
        return self


class DetectionInputs(Contract):
    """Block `inputs`, the only source of `detection_rev`."""

    correlation_rev: CorrelationRev
    signature_rev: ConfigRev
    engine_rev: EngineRev
    overrides: Mapping[str, str]


class DetectionCounts(Contract):
    """Quality of a detection."""

    model_config = ConfigDict(extra="allow")
    __pydantic_extra__: dict[str, Count] = Field(init=False)

    instances: Count
    incomplete: Count


class DetectionRun(Contract):
    """The file `detection.json`: one detection on a correlation."""

    schema_version: FirstVersion
    detection_rev: DetectionRev
    inputs: DetectionInputs
    quality: DetectionCounts

    @classmethod
    def from_inputs(
        cls, inputs: DetectionInputs, quality: DetectionCounts
    ) -> Self:
        """Calculate the revision and build the record."""
        return cls(
            schema_version=1,
            detection_rev=compute_detection_rev(inputs),
            inputs=inputs,
            quality=quality,
        )

    @model_validator(mode="after")
    def _check_id(self) -> Self:
        check_content_id(self.detection_rev, compute_detection_rev(self.inputs))
        return self


def compute_correlation_rev(inputs: CorrelationInputs) -> str:
    """Return the cache key of S5, known before the stage runs."""
    return f"cr-{compute_json_rev(inputs.model_dump(mode='json'))}"


def compute_detection_rev(inputs: DetectionInputs) -> str:
    """Return the cache key of S6, known before the stage runs."""
    return f"dt-{compute_json_rev(inputs.model_dump(mode='json'))}"
