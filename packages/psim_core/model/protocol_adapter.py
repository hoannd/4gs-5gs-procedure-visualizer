"""Protocol adapter: a file that says how to read one protocol (Z.2.7).

Do not mix it up with an adapter of the hexagonal architecture. This one is
data in `content/adapters/`, and no protocol name is in the code.
"""

from collections.abc import Mapping
from enum import StrEnum
from typing import Annotated, Any, Final, Self

from pydantic import ConfigDict, Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import (
    Contract,
    NonEmptyTuple,
    Omittable,
    UniqueSeveralTuple,
)
from psim_core.model.identifiers import MessageType
from psim_core.model.vocabulary import MessageKind

FieldName = Annotated[
    str, Field(pattern=r"^[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*$")
]


class AdapterTransport(StrEnum):
    """What carries the protocol. `nested` means another protocol."""

    SCTP = "sctp"
    UDP = "udp"
    TCP = "tcp"
    NESTED = "nested"


class HTTPMethod(StrEnum):
    """Method of a service operation."""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


class TypedMessage(Contract):
    """Standard name and role of a message."""

    type: MessageType
    kind: MessageKind


class MessageRule(Contract):
    """Rule for a message without a message type field."""

    when: Annotated[Mapping[str, str], Field(min_length=1)]
    set: TypedMessage


class ServiceOperation(Contract):
    """Method and path of a service operation."""

    method: HTTPMethod
    path: Annotated[str, Field(pattern=r"^/")]
    operation: Annotated[str, Field(pattern=r"^[A-Za-z0-9_]+$")]
    ids: tuple[str, ...] = ()


_MESSAGE_RULES: Final[dict[str, Any]] = {
    "anyOf": [{"required": ["types"]}, {"required": ["operations"]}]
}


class MessageMapping(Contract):
    """How a message gets its standard name."""

    model_config = ConfigDict(json_schema_extra=_MESSAGE_RULES)

    key: NonEmptyTuple[FieldName]
    types: Omittable[
        Annotated[Mapping[str, TypedMessage], Field(min_length=1)]
    ] = None
    rules: tuple[MessageRule, ...] = ()
    operations: Omittable[tuple[ServiceOperation, ...]] = None

    @model_validator(mode="after")
    def _check_names(self) -> Self:
        if self.types is None and self.operations is None:
            raise PydanticCustomError(
                "message_mapping", "give types, operations or both"
            )
        return self


class IdentifierSource(Contract):
    """Field of an identifier, with the fields that belong to it."""

    field: FieldName
    with_: Annotated[Omittable[FieldName], Field(alias="with")] = None
    role: Omittable[str] = None
    role_from: Omittable[FieldName] = None
    occurrence: Omittable[Annotated[int, Field(ge=1)]] = None


class CauseSource(Contract):
    """Fields that hold the cause, and the values that mean success."""

    fields: NonEmptyTuple[FieldName]
    accept: tuple[str, ...] = ()


class MappedAttribute(Contract):
    """Attribute whose number gets a name."""

    field: FieldName
    map: Mapping[str, str]


class NestedPDU(Contract):
    """Field that holds a PDU of another adapter."""

    field: FieldName
    adapter: str


class MessageDirection(Contract):
    """Message keys that say the direction of the nested PDU."""

    uplink: tuple[str, ...]
    downlink: tuple[str, ...]


class ProtocolAdapter(Contract):
    """One file of `content/adapters/`."""

    adapter: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    transport: AdapterTransport | UniqueSeveralTuple[AdapterTransport]
    detect: str
    message: MessageMapping
    ids: Mapping[str, FieldName | IdentifierSource]
    txn: Omittable[NonEmptyTuple[FieldName]] = None
    cause: Omittable[CauseSource] = None
    attrs: Mapping[str, FieldName | MappedAttribute] = Field(
        default_factory=dict
    )
    json_paths: tuple[str, ...] = ()
    nested: tuple[NestedPDU, ...] = ()
    direction: Omittable[MessageDirection] = None
