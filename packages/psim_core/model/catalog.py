"""Entities of the catalog: the rows of table B5-7 that S1 to S7 write."""

from collections.abc import Mapping
from typing import Final, Self

from pydantic import AwareDatetime, Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import (
    Contract,
    Count,
    FirstVersion,
    Fraction,
    UniqueTuple,
)
from psim_core.model.decode_manifest import DecodeManifest
from psim_core.model.evidence_pack import (
    BindingReason,
    HiddenConnection,
    Outcome,
    check_binding_state,
)
from psim_core.model.identifiers import (
    CorrelationRev,
    DetectionRev,
    InstanceId,
    ManifestId,
    MessageKey,
    PackId,
    SHA256Hex,
    StepId,
    TraceId,
    UEId,
    VariantKey,
)
from psim_core.model.run_records import DetectionRun
from psim_core.model.topology_map import TopologyMap
from psim_core.model.vocabulary import (
    BindingMethod,
    BindingState,
    ClosingReason,
    DecodeQuality,
    InstanceOrigin,
    PackStatus,
    PrivacyProfile,
    ReviewStatus,
    TraceClass,
    TraceStatus,
)

_REVIEWED: Final = frozenset({ReviewStatus.APPROVED, ReviewStatus.PUBLISHED})


def _check_order(first: int, last: int) -> None:
    if last < first:
        raise PydanticCustomError("time_range", "the end is before the start")


def _check_run(identifier: str, revision: str) -> None:
    # `ue-<cr12>-<n>` and `pi-<dt12>-<n>` carry the hash of their run.
    if identifier.split("-")[1] != revision.split("-")[1]:
        raise PydanticCustomError(
            "run_id", "the identifier does not belong to this run"
        )


class Trace(Contract):
    """One merged capture. Times are nanoseconds since 1970 in UTC."""

    trace_id: TraceId
    trace_class: TraceClass
    status: TraceStatus
    capture_points: UniqueTuple[str]
    first_ts: Count
    last_ts: Count
    frame_count: Count
    merged_sha256: SHA256Hex

    @model_validator(mode="after")
    def _check_time_range(self) -> Self:
        _check_order(self.first_ts, self.last_ts)
        return self


class SavedTopology(Contract):
    """The Topology Map that a person edits, before a manifest has it."""

    topology: TopologyMap
    saved_by: str = Field(min_length=1)
    saved_at: AwareDatetime


class CatalogedManifest(Contract):
    """A Decode Manifest, and who made it first."""

    manifest: DecodeManifest
    created_by: str
    created_at: AwareDatetime


class CatalogedDetection(Contract):
    """One run of S6, and whether the Studio lists its instances (AD-21)."""

    run: DetectionRun
    # When the run gave its result first. None for a run of a version of PSIM
    # that did not keep the time.
    detected_at: AwareDatetime | None
    is_current: bool


class UEIdentifier(Contract):
    """An identifier of a UE and the time in which it is valid (C.6.1)."""

    kind: str
    value: str = Field(repr=False)
    scope: str | None = None
    valid_from: Count
    valid_to: Count
    evidence_key: MessageKey

    @model_validator(mode="after")
    def _check_time_range(self) -> Self:
        _check_order(self.valid_from, self.valid_to)
        return self


class UEContext(Contract):
    """One UE in one correlation (table C6-6)."""

    ue_id: UEId
    correlation_rev: CorrelationRev
    identifiers: tuple[UEIdentifier, ...]
    first_ts: Count
    last_ts: Count
    interfaces: Mapping[str, Count]
    merged_from: tuple[str, ...] = Field(default=(), repr=False)
    conflicts: tuple[str, ...] = Field(default=(), repr=False)

    @model_validator(mode="after")
    def _check_consistency(self) -> Self:
        _check_order(self.first_ts, self.last_ts)
        _check_run(self.ue_id, self.correlation_rev)
        return self


class InstanceConfidence(Contract):
    """Score of a Procedure Instance and its four parts (table C7-5)."""

    score: Fraction
    completeness: Fraction
    ending: Fraction
    classification: Fraction
    linking: Fraction


class VariantScore(Contract):
    """Another variant of the family that also fits the messages."""

    variant_key: VariantKey
    score: Fraction


class MatchedMessage(Contract):
    """A message and the condition of the signature that it met."""

    message_key: MessageKey
    ref: str


class InterfaceCoverage(Contract):
    """Interfaces of the signature that the trace has or does not have."""

    present: UniqueTuple[str]
    absent: UniqueTuple[str]
    # Messages of the signature on the absent interfaces (C.7.5).
    hidden_messages: Count = 0


class ProcedureInstance(Contract):
    """One run of a signature (table C7-8)."""

    instance_id: InstanceId
    detection_rev: DetectionRev
    ue_id: UEId
    family: str
    signature_id: str
    variant_key: VariantKey
    alternatives: tuple[VariantScore, ...] = ()
    outcome: Outcome
    confidence: InstanceConfidence
    t_start: Count
    t_end: Count
    message_keys: tuple[MatchedMessage, ...]
    coverage: InterfaceCoverage
    ciphered_count: Count
    parent: InstanceId | None = None
    children: UniqueTuple[InstanceId] = ()
    # An instance that a person made has no reason, because nothing ran.
    closed_by: ClosingReason | None
    origin: InstanceOrigin

    @model_validator(mode="after")
    def _check_consistency(self) -> Self:
        _check_order(self.t_start, self.t_end)
        for identifier in (self.instance_id, self.parent, *self.children):
            if identifier is not None:
                _check_run(identifier, self.detection_rev)
        is_manual = self.origin is InstanceOrigin.MANUAL
        if is_manual != self.instance_id.split("-")[2].startswith("m"):
            raise PydanticCustomError(
                "origin", "the identifier does not fit the origin"
            )
        if is_manual != (self.closed_by is None):
            raise PydanticCustomError(
                "origin", "only a manual instance has no closing reason"
            )
        return self


class Binding(Contract):
    """Link between a step and its messages, with the state of its review."""

    instance_id: InstanceId
    step_id: StepId
    content_rev: str
    state: BindingState
    # The first key is the message that the popup shows first.
    message_keys: UniqueTuple[MessageKey]
    # Other messages that the step could have, for the review.
    alternatives: UniqueTuple[MessageKey] = ()
    # The TLS connections of a step with the method `window`.
    hidden_connections: tuple[HiddenConnection, ...] = ()
    decode_quality: DecodeQuality | None = None
    method: BindingMethod
    confidence: Fraction
    reason: BindingReason | None = None
    review_status: ReviewStatus = ReviewStatus.DRAFT
    reviewed_by: str | None = None

    @model_validator(mode="after")
    def _check_consistency(self) -> Self:
        check_binding_state(
            self.state, self.message_keys, self.method, self.reason
        )
        if self.review_status in _REVIEWED and self.reviewed_by is None:
            raise PydanticCustomError(
                "review", "an approved binding needs its reviewer"
            )
        return self


class CatalogedPack(Contract):
    """Row of an Evidence Pack. `pack.json` in the store has the rest."""

    pack_id: PackId
    instance_id: InstanceId
    content_rev: str
    manifest_id: ManifestId
    schema_version: FirstVersion
    privacy_profile: PrivacyProfile
    status: PackStatus
    supersedes: PackId | None = None
    prepared_by: str
    approved_by: str
    approved_at: AwareDatetime


class ContentRevision(Contract):
    """One build of the content, with the steps of each variant."""

    content_rev: str
    built_at: AwareDatetime
    variants: Mapping[VariantKey, UniqueTuple[StepId]]
