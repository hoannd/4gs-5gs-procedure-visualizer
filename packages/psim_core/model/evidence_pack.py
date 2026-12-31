"""Evidence Pack: the four JSON files of a pack and the index (Z.2.4)."""

from collections.abc import Mapping, Sequence
from typing import Annotated, Any, Final, Literal, Self

from pydantic import AwareDatetime, ConfigDict, Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import (
    Contract,
    Count,
    FirstVersion,
    Fraction,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.identifiers import (
    InstanceId,
    ManifestId,
    MessageKey,
    PackId,
    SHA256Hex,
    StepId,
    TracePrefix,
)
from psim_core.model.vocabulary import (
    AnnotationOrigin,
    BindingMethod,
    BindingState,
    DecodeQuality,
    PackStatus,
    PrivacyProfile,
    TraceClass,
)

Outcome = Annotated[
    str, Field(pattern=r"^(success|failure|late|timeout|incomplete)::.+$")
]
# A code of table E4-6 or the words of a reviewer, but never only spaces.
BindingReason = Annotated[str, Field(pattern=r"\S")]
# Two steps give two nodes to one lifeline. The code ends with the lifeline.
ROLE_CONFLICT: Final = "role_conflict:"
AnnotationTarget = Annotated[
    str, Field(pattern=r"^(pack|step:.+|message:[0-9]+\.[0-9]+)$")
]

# Methods that can find a message whose type cannot be read (B.5.3).
_CIPHERED_METHODS: Final = (
    BindingMethod.POSITIONAL,
    BindingMethod.WINDOW,
    BindingMethod.MANUAL,
)
# States that a viewer cannot understand without a reason (Z.2.4).
_EXPLAINED_STATES: Final = (BindingState.NO_PACKET, BindingState.CIPHERED)
_KEY_COUNT_MIN: Final = {
    BindingState.BOUND: 1,
    BindingState.BOUND_MULTI: 2,
}


def check_binding_state(
    state: BindingState,
    message_keys: Sequence[str],
    method: BindingMethod,
    reason: str | None,
) -> None:
    """Refuse a binding that does not fit its state (table B5-4, Z.2.4).

    Raises:
        PydanticCustomError: The binding breaks the rule of its state.
    """
    if state is BindingState.NO_PACKET and message_keys:
        raise PydanticCustomError(
            "binding_state", "a step without a packet has no message key"
        )
    if len(message_keys) < _KEY_COUNT_MIN.get(state, 0):
        raise PydanticCustomError(
            "binding_state", "the state needs more message keys"
        )
    if state is BindingState.CIPHERED and method not in _CIPHERED_METHODS:
        raise PydanticCustomError(
            "binding_state", "this method cannot bind a ciphered message"
        )
    if state in _EXPLAINED_STATES and reason is None:
        raise PydanticCustomError(
            "binding_state", "the state needs a reason that is not empty"
        )


def _when_state(state: BindingState, rule: dict[str, Any]) -> dict[str, Any]:
    return {
        "if": {"properties": {"state": {"const": state.value}}},
        "then": rule,
    }


_BINDING_RULES: Final[dict[str, Any]] = {
    "allOf": [
        _when_state(
            BindingState.NO_PACKET,
            {
                "properties": {
                    "message_keys": {"maxItems": 0},
                    "reason": {"type": "string"},
                },
                "required": ["reason"],
            },
        ),
        *(
            _when_state(
                state, {"properties": {"message_keys": {"minItems": count}}}
            )
            for state, count in _KEY_COUNT_MIN.items()
        ),
        _when_state(
            BindingState.CIPHERED,
            {
                "properties": {
                    "method": {
                        "enum": [item.value for item in _CIPHERED_METHODS]
                    },
                    "reason": {"type": "string"},
                },
                "required": ["reason"],
            },
        ),
    ]
}


class HiddenConnection(Contract):
    """What is known about TLS data that nobody can read (table C3-13).

    The two ends are nodes of the Topology Map.
    """

    client: str
    server: str
    server_name: Omittable[str] = None
    version: Omittable[str] = None
    # All data of the times in which the connection was active during the
    # procedure. A record has no known border of a message.
    records: Omittable[Count] = None
    size: Omittable[Count] = None


class PackBinding(Contract):
    """Binding of one step in `bindings.json`."""

    model_config = ConfigDict(json_schema_extra=_BINDING_RULES)

    step: StepId
    state: BindingState
    message_keys: tuple[MessageKey, ...]
    decode_quality: DecodeQuality | None = None
    method: BindingMethod
    confidence: Fraction
    reason: BindingReason | None = None
    alternatives: tuple[MessageKey, ...] = ()
    # Only for the method `window`.
    hidden_connections: Omittable[NonEmptyTuple[HiddenConnection]] = None
    carried: Omittable[bool] = None
    reviewed_by: str | None = None

    @model_validator(mode="after")
    def _check_state(self) -> Self:
        check_binding_state(
            self.state, self.message_keys, self.method, self.reason
        )
        return self


class BindingsDocument(Contract):
    """The file `bindings.json`."""

    schema_version: FirstVersion
    pack_id: str
    roles: Mapping[str, str]
    bindings: tuple[PackBinding, ...]


class BindingCounts(Contract):
    """Number of steps in each state."""

    model_config = ConfigDict(extra="allow")
    __pydantic_extra__: dict[str, Count] = Field(init=False)

    BOUND: Count
    BOUND_MULTI: Count
    CIPHERED: Count
    NO_PACKET: Count


class PackFile(Contract):
    """Hash of one file of the pack."""

    path: str
    sha256: SHA256Hex


class EvidencePack(Contract):
    """The file `pack.json`."""

    schema_version: FirstVersion
    pack_id: PackId
    variant: str
    instance_id: InstanceId
    outcome: Outcome
    content_rev: str
    manifest_id: ManifestId
    # The version that decoded the messages. An older pack does not have it.
    wireshark: Omittable[str] = None
    trace_id12: TracePrefix
    trace_class: Omittable[TraceClass] = None
    privacy_profile: PrivacyProfile
    status: PackStatus
    supersedes: str | None = None
    prepared_by: str
    approved_by: str
    approved_at: AwareDatetime
    counts: BindingCounts
    files: tuple[PackFile, ...]


_ANNOTATION_RULES: Final[dict[str, Any]] = {
    "if": {
        "properties": {"origin": {"const": AnnotationOrigin.AI_DRAFT.value}}
    },
    "then": {
        "required": ["accepted_by"],
        "properties": {"accepted_by": {"type": "string"}},
    },
}


class PackAnnotation(Contract):
    """One accepted annotation of a pack."""

    model_config = ConfigDict(json_schema_extra=_ANNOTATION_RULES)

    target: AnnotationTarget
    origin: AnnotationOrigin
    author: str
    accepted_by: str | None = None
    text: str

    @model_validator(mode="after")
    def _check_acceptance(self) -> Self:
        if (
            self.origin is AnnotationOrigin.AI_DRAFT
            and self.accepted_by is None
        ):
            raise PydanticCustomError(
                "annotation", "a person must accept the draft of an AI"
            )
        return self


class AnnotationsDocument(Contract):
    """The file `annotations.json`."""

    schema_version: FirstVersion
    pack_id: str
    annotations: tuple[PackAnnotation, ...]


class IndexedPack(Contract):
    """Entry of a published pack in the index."""

    pack_id: str
    outcome: str
    privacy_profile: PrivacyProfile
    content_rev: str
    status: Omittable[Literal["published", "superseded"]] = None
    label: Omittable[str] = None
    counts: Mapping[str, int]


class VariantPacks(Contract):
    """All published packs of one variant."""

    default: str | None
    packs: tuple[IndexedPack, ...]


class EvidenceIndex(Contract):
    """The file `evidence/index.json`."""

    schema_version: FirstVersion
    version: Annotated[int, Field(ge=1)]
    variants: Mapping[str, VariantPacks]
