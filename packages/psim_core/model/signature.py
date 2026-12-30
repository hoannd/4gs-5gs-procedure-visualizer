"""Signature: how to find a procedure in a trace (C.7.1 and Z.2.9)."""

from collections.abc import Mapping
from typing import Annotated, Any, Final, Literal, Self

from pydantic import (
    ConfigDict,
    Discriminator,
    Field,
    RootModel,
    Tag,
    model_validator,
)
from pydantic_core import PydanticCustomError

from psim_core.model.content_values import describe_one_of, require_one_of
from psim_core.model.contract import (
    REFUSE_BOOL,
    Contract,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.identifiers import MessageType, VariantKey

Family = Annotated[str, Field(pattern=r"^(4g|5g)/[a-z0-9]+(-[a-z0-9]+)*$")]
Reference = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*$")]
Duration = Annotated[str, Field(pattern=r"^[0-9]+(ms|s|m|h)$")]
RecordField = Annotated[
    str, Field(pattern=r"^(cause|cause_class|kind|attrs\.[a-z0-9_]+)$")
]
TrackedState = Literal["idle", "connected", "registered", "deregistered"]
Where = Annotated[Mapping[RecordField, str], Field(min_length=1)]
_Repeat = Annotated[int, Field(ge=1), REFUSE_BOOL]

_NEIGHBOUR_CHOICES: Final = (("msg_type",), ("protocol",))


class NeighbourMessage(Contract):
    """Message, or any message of a protocol, close to another message."""

    model_config = ConfigDict(
        json_schema_extra=describe_one_of(*_NEIGHBOUR_CHOICES)
    )

    msg_type: Omittable[MessageType] = None
    protocol: Omittable[str] = None
    within: Duration

    @model_validator(mode="after")
    def _check_choice(self) -> Self:
        require_one_of(self, *_NEIGHBOUR_CHOICES)
        return self


class MessageCondition(Contract):
    """Condition on one message, with its context (table Z2-6)."""

    ref: Omittable[Reference] = None
    msg_type: MessageType
    where: Omittable[Where] = None
    interface: Omittable[str] = None
    # The types of the message directly around this one (ADR-PSIM-046).
    inside: Omittable[NonEmptyTuple[MessageType]] = None
    after: Omittable[Reference] = None
    count: _Repeat = 1
    ue_state: Omittable[TrackedState] = None
    without_prior: Omittable[NeighbourMessage] = None
    without_next: Omittable[NeighbourMessage] = None
    fallback: bool = False
    last: bool = False


class NamedCondition(MessageCondition):
    """Condition that other parts of the signature can name."""

    ref: Reference


class ConditionChoice(Contract):
    """List in which one condition is enough."""

    any: NonEmptyTuple[NamedCondition]


class PriorMessage(Contract):
    """Message in the time before the instance opened."""

    msg_type: MessageType
    where: Omittable[Where] = None
    # Without this interface in the trace, silence proves nothing
    # (ADR-PSIM-046).
    interface: Omittable[str] = None
    before: Duration


_TEST_CHOICES: Final = (
    ("present",),
    ("absent",),
    ("on", "where"),
    ("ue_state",),
    ("any",),
)


class VariantTest(Contract):
    """One test that separates the variants of a family."""

    model_config = ConfigDict(json_schema_extra=describe_one_of(*_TEST_CHOICES))

    present: Omittable[Reference | PriorMessage] = None
    absent: Omittable[Reference | PriorMessage] = None
    on: Omittable[Reference] = None
    where: Omittable[Where] = None
    ue_state: Omittable[TrackedState] = None
    any: Omittable[Annotated[tuple[VariantTest, ...], Field(min_length=2)]] = (
        None
    )

    @model_validator(mode="after")
    def _check_choice(self) -> Self:
        require_one_of(self, *_TEST_CHOICES)
        return self


class VariantEvidence(VariantTest):
    """Test with a weight."""

    weight: Annotated[int, Field(ge=1, le=3), REFUSE_BOOL]


class SignedVariant(Contract):
    """Variant of the family, and the key that its scenario uses."""

    variant: VariantKey
    signature: str
    when: Omittable[NonEmptyTuple[VariantEvidence]] = None


class _Signature(Contract):
    family: Family
    expected: tuple[MessageCondition, ...] = ()
    exclude: tuple[MessageCondition, ...] = ()
    window: Omittable[Duration] = None
    failures: tuple[str, ...] = ()


class SimpleSignature(_Signature):
    """Family that a chain of messages describes."""

    start: ConditionChoice
    required: tuple[MessageCondition, ...] = ()
    end: ConditionChoice
    # What a run that reached its end leaves the UE in (ADR-PSIM-045).
    ue_state_after: Omittable[NonEmptyTuple[TrackedState]] = None
    variants: Omittable[NonEmptyTuple[SignedVariant]] = None


class SignatureComponent(Contract):
    """One family in a chain of families."""

    ref: Reference
    family: Family
    where: Omittable[Where] = None
    ue_state: Omittable[TrackedState] = None
    start_ref: Omittable[Reference] = None
    within: Omittable[Duration] = None


class CompositeSignature(_Signature):
    """Family that a chain of other families describes."""

    sequence: Annotated[tuple[SignatureComponent, ...], Field(min_length=2)]
    variants: NonEmptyTuple[SignedVariant]


def _get_signature_tag(value: object) -> str:
    composite = (
        "sequence" in value
        if isinstance(value, Mapping)
        else isinstance(value, CompositeSignature)
    )
    return "composite" if composite else "simple"


class SignatureFile(
    RootModel[
        Annotated[
            Annotated[SimpleSignature, Tag("simple")]
            | Annotated[CompositeSignature, Tag("composite")],
            Discriminator(_get_signature_tag),
        ]
    ]
):
    """One signature file in `content/signatures/`."""

    model_config = ConfigDict(frozen=True, strict=True)


MessagePattern = Annotated[
    str, Field(pattern=r"^[a-z0-9-]+\.([A-Za-z0-9_.]+|\*)$")
]


class BadMessage(Contract):
    """Message that says that the procedure failed."""

    msg_type: MessagePattern
    where: Omittable[Mapping[RecordField, str]] = None
    final: bool = True


class MissingAnswer(Contract):
    """Request that gets no answer in time."""

    request: MessagePattern
    response: MessagePattern
    timer: Omittable[str] = None
    # The operator of the network sets some limits.
    limit: Duration | Literal["operator"]
    attempts: _Repeat = 1


class FailureChoice(Contract):
    """List in which one failure is enough."""

    any: Annotated[tuple[BadMessage | MissingAnswer, ...], Field(min_length=1)]


def _describe_failure_kinds() -> dict[str, Any]:
    # The two classes are closed, so one field tells them apart.
    def describe(field: str) -> dict[str, Any]:
        items = {"items": {"required": [field]}}
        return {"properties": {"when": {"properties": {"any": items}}}}

    return {
        "if": {"properties": {"kind": {"const": "timeout"}}},
        "then": describe("request"),
        "else": describe("msg_type"),
    }


class FailureSignature(Contract):
    """One way in which a procedure fails."""

    model_config = ConfigDict(json_schema_extra=_describe_failure_kinds())

    id: str
    kind: Literal["reject", "cause", "timeout"]
    when: FailureChoice
    reason: str

    @model_validator(mode="after")
    def _check_kind(self) -> Self:
        expected = MissingAnswer if self.kind == "timeout" else BadMessage
        if not all(isinstance(item, expected) for item in self.when.any):
            raise PydanticCustomError(
                "failure_kind",
                "a timeout needs request, response and limit, "
                "any other kind needs msg_type",
            )
        return self


class FailureSignatureFile(Contract):
    """One file `<family>.failures.yaml`."""

    family: Annotated[
        str, Field(pattern=r"^(4g|5g)/(\*|[a-z0-9]+(-[a-z0-9]+)*)$")
    ]
    failures: NonEmptyTuple[FailureSignature]
