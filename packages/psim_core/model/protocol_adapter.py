"""Protocol adapter: a file that says how to read one protocol (Z.2.7).

Do not mix it up with an adapter of the hexagonal architecture. This one is
data in `content/adapters/`, and no protocol name is in the code.
"""

import re
from collections.abc import Iterator, Mapping
from enum import StrEnum
from typing import Annotated, Any, Final, Self

from pydantic import AfterValidator, ConfigDict, Field, model_validator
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


def _check_pattern(text: str) -> str:
    try:
        group_count = re.compile(text).groups
    except re.PatternError as err:
        raise PydanticCustomError(
            "value_pattern", "not a regular expression"
        ) from err
    if group_count != 1:
        raise PydanticCustomError(
            "value_pattern", "the pattern needs exactly one group"
        )
    return text


# A regular expression with one group. The group is the wanted part of a value.
ValuePattern = Annotated[
    str, Field(min_length=1), AfterValidator(_check_pattern)
]


# The value of the identifier in a template. Other names are fields.
TEMPLATE_VALUE: Final = "value"
TEMPLATE_NAME: Final = re.compile(r"\{([^{}]*)\}")
IdentifierTemplate = Annotated[
    str,
    Field(
        pattern=r"^([^{}]|\{[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*\})*"
        r"\{value\}([^{}]|\{[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*\})*$"
    ),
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
    # The words for a person. Without it, they come from the standard name.
    name: Omittable[str] = None
    # The message can list several UEs, so it does not link their numbers.
    multi_ue: Omittable[bool] = None


class MessageRule(Contract):
    """Rule for a message without a message type field."""

    when: Annotated[Mapping[str, str], Field(min_length=1)]
    set: TypedMessage


OperationName = Annotated[str, Field(pattern=r"^[A-Za-z0-9_]+$")]


class ServiceOperation(Contract):
    """Method and path of a service operation."""

    method: HTTPMethod
    path: Annotated[str, Field(pattern=r"^/")]
    operation: OperationName
    ids: tuple[str, ...] = ()


class NotificationRule(Contract):
    """A request to an address that its receiver gave in another request."""

    operation: OperationName
    method: HTTPMethod
    # The operations whose request gives the address, and the place of the
    # address in the body. The sender can add one of the endings to it.
    after: NonEmptyTuple[OperationName]
    uri: Annotated[str, Field(pattern=r"^/")]
    endings: tuple[Annotated[str, Field(pattern=r"^/")], ...] = ()
    # Values of the header that names a notification.
    callbacks: NonEmptyTuple[str]
    # Kind of the identifier that has the address, in both requests. Without
    # it, the address is not one of a UE, and only the header gives the name.
    id: Omittable[str] = None


class NotificationMapping(Contract):
    """How a notification gets its name. Its path has no pattern."""

    # The header that names a notification, in small letters.
    header: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    name_field: FieldName
    value_field: FieldName
    # The first part of the address of a request. The path is the rest.
    authority_field: FieldName
    # A body has this field for each value, as `/place:value`.
    body_field: FieldName
    types: NonEmptyTuple[NotificationRule]

    @model_validator(mode="after")
    def _check_operations(self) -> Self:
        names = [rule.operation for rule in self.types]
        # The header can also have the name of the operation.
        values = [
            value
            for rule in self.types
            for value in {
                name.casefold() for name in (rule.operation, *rule.callbacks)
            }
        ]
        if len({*names}) < len(names) or len({*values}) < len(values):
            raise PydanticCustomError(
                "notification_mapping",
                "an operation or a value of the header is there twice",
            )
        return self


class MessageParts(Contract):
    """How a protocol divides one message into several PDUs."""

    field: FieldName
    # Values of the field in the first part and in the other parts. A PDU with
    # another value is not a part of a message.
    start: NonEmptyTuple[str]
    body: NonEmptyTuple[str]
    # This field is true in the last part of the message.
    last: FieldName


class LostHeader(Contract):
    """How the decoder shows a header that it cannot read."""

    field: FieldName
    value: Annotated[str, Field(min_length=1)]
    # A body that the decoder read has this field.
    body_field: FieldName


_OPERATION_KEY_LENGTH: Final = 3
_MESSAGE_RULES: Final[dict[str, Any]] = {
    "anyOf": [{"required": ["types"]}, {"required": ["operations"]}]
}


class MessageMapping(Contract):
    """How a message gets its standard name.

    The values of the fields in `key`, joined with commas, are the key in
    `types`. A field without a value is left out. With `operations`, the
    three fields are the method, the path and the status, in this order.
    """

    model_config = ConfigDict(json_schema_extra=_MESSAGE_RULES)

    key: NonEmptyTuple[FieldName]
    types: Omittable[
        Annotated[Mapping[str, TypedMessage], Field(min_length=1)]
    ] = None
    rules: tuple[MessageRule, ...] = ()
    operations: Omittable[tuple[ServiceOperation, ...]] = None
    # Only with `operations`.
    notifications: Omittable[NotificationMapping] = None
    # A message whose content is ciphered, and one without any key field.
    ciphered: Omittable[TypedMessage] = None
    keyless: Omittable[TypedMessage] = None
    parts: Omittable[MessageParts] = None
    lost: Omittable[LostHeader] = None

    @model_validator(mode="after")
    def _check_names(self) -> Self:
        if self.types is None and self.operations is None:
            raise PydanticCustomError(
                "message_mapping", "give types, operations or both"
            )
        if (
            self.operations is not None
            and len(self.key) != _OPERATION_KEY_LENGTH
        ):
            raise PydanticCustomError(
                "message_mapping",
                "operations need the fields of method, path and status",
            )
        if self.notifications is not None and self.operations is None:
            raise PydanticCustomError(
                "message_mapping", "notifications need operations"
            )
        return self


class IdentifierScope(StrEnum):
    """End of the message where an identifier is unique."""

    # The address of the node that sends or receives the message.
    SENDER = "sender"
    RECEIVER = "receiver"
    # The name of the node that answers the requests.
    SERVER = "server"


class NodeScope(Contract):
    """The end of the message that has this node type."""

    node: Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*$")]


class PartnerForm(StrEnum):
    """How the field in `with` writes its value."""

    # The bytes of an IP address, without the name of its version.
    ADDRESS_BYTES = "address_bytes"


class IdentifierSource(Contract):
    """Field of an identifier, with the fields that belong to it."""

    field: FieldName
    # The identifier in the form of another protocol. `{value}` is the value of
    # `field`, and any other name in braces is a field of the same message.
    # Without one of these fields, the message does not have the identifier.
    template: Omittable[IdentifierTemplate] = None
    with_: Annotated[Omittable[FieldName], Field(alias="with")] = None
    # Without it, the value of `with` is already in the common form.
    with_form: Omittable[PartnerForm] = None
    role: Omittable[str] = None
    role_from: Omittable[FieldName] = None
    # Names in place of the values of `role_from`.
    roles: Omittable[Mapping[str, str]] = None
    occurrence: Omittable[Annotated[int, Field(ge=1)]] = None
    pattern: Omittable[ValuePattern] = None
    # Two dissectors can write one number in two ways, with `0x` or without.
    prefix: Omittable[str] = None
    # Values that mean "no identifier yet".
    omit: Omittable[tuple[str, ...]] = None
    scope: Omittable[IdentifierScope | NodeScope] = None

    @property
    def template_fields(self) -> tuple[str, ...]:
        """The fields that the template adds to the value."""
        return tuple(
            name
            for name in TEMPLATE_NAME.findall(self.template or "")
            if name != TEMPLATE_VALUE
        )


class CauseSource(Contract):
    """Fields that hold the cause, and the values that mean success."""

    fields: NonEmptyTuple[FieldName]
    accept: tuple[str, ...] = ()
    # Names of the values, by field. With a name, the cause starts with the
    # last word of the field, such as `group:name`.
    names: Omittable[Mapping[FieldName, Mapping[str, str]]] = None


class MappedAttribute(Contract):
    """Attribute whose number gets a name, or that is a part of a value."""

    field: FieldName
    map: Omittable[Mapping[str, str]] = None
    pattern: Omittable[ValuePattern] = None


class ElementNames(Contract):
    """Names for a nested PDU without a message type of its own.

    The message around it says what the PDU is, in a value of `field`.
    """

    field: FieldName
    pattern: ValuePattern
    names: Annotated[Mapping[str, str], Field(min_length=1)]


class NestedPDU(Contract):
    """Field that holds a PDU of another adapter."""

    field: FieldName
    adapter: str
    elements: Omittable[ElementNames] = None


class MessageDirection(Contract):
    """Message keys that say the direction of the nested PDU."""

    uplink: tuple[str, ...]
    downlink: tuple[str, ...]


def _iterate_message_fields(message: MessageMapping) -> Iterator[str]:
    yield from message.key
    for rule in message.rules:
        yield from rule.when
    if message.parts is not None:
        yield message.parts.field
        yield message.parts.last
    if message.lost is not None:
        yield message.lost.field
        yield message.lost.body_field
    if message.notifications is not None:
        yield message.notifications.name_field
        yield message.notifications.value_field
        yield message.notifications.authority_field
        yield message.notifications.body_field


class ProtocolAdapter(Contract):
    """One file of `content/adapters/`."""

    adapter: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    transport: AdapterTransport | UniqueSeveralTuple[AdapterTransport]
    detect: str
    message: MessageMapping
    # An identifier with a list can come from each source in it.
    ids: Mapping[
        str, FieldName | IdentifierSource | NonEmptyTuple[IdentifierSource]
    ]
    txn: Omittable[NonEmptyTuple[FieldName]] = None
    cause: Omittable[CauseSource] = None
    attrs: Mapping[str, FieldName | MappedAttribute] = Field(
        default_factory=dict
    )
    nested: tuple[NestedPDU, ...] = ()
    direction: Omittable[MessageDirection] = None

    def list_fields(self) -> tuple[str, ...]:
        """Return each field that the Index pass must read."""
        return tuple(dict.fromkeys(self._iterate_fields()))

    def list_sources(self, kind: str) -> tuple[IdentifierSource, ...]:
        """Return where this kind of identifier comes from."""
        source = self.ids.get(kind, ())
        if isinstance(source, str):
            return (IdentifierSource(field=source),)
        if isinstance(source, IdentifierSource):
            return (source,)
        return source

    def list_identifier_names(self) -> tuple[str, ...]:
        """Return each kind of identifier, also those of a path."""
        names = [*self.ids]
        for operation in self.message.operations or ():
            names += operation.ids
        if self.message.notifications is not None:
            rules = self.message.notifications.types
            names += [rule.id for rule in rules if rule.id is not None]
        return tuple(dict.fromkeys(names))

    def _iterate_fields(self) -> Iterator[str]:
        yield from _iterate_message_fields(self.message)
        for nested in self.nested:
            if nested.elements is not None:
                yield nested.elements.field
        for kind in self.ids:
            for source in self.list_sources(kind):
                yield source.field
                yield from source.template_fields
                yield from filter(None, (source.with_, source.role_from))
        yield from self.txn or ()
        if self.cause is not None:
            yield from self.cause.fields
        for attribute in self.attrs.values():
            yield attribute if isinstance(attribute, str) else attribute.field
