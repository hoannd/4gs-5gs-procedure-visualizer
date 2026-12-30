"""What the generators of the Message Spec Catalog need (D.5.6).

A generator reads a 3GPP file that stays outside the repository. These files
say which messages it makes, and why a result differs from a second source.
"""

from collections.abc import Mapping
from enum import StrEnum
from typing import Annotated, Self

from pydantic import Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.content_values import SpecDocument
from psim_core.model.contract import (
    REFUSE_BOOL,
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.identifiers import MessageType
from psim_core.model.protocol_adapter import OperationName

# Start of a clause number, such as 9.1.
ClausePrefix = Annotated[str, Field(pattern=r"^[0-9A-Z]+(\.[0-9]+)*$")]


class ASN1Document(Contract):
    """One document with ASN.1 modules, and the messages to take from it."""

    doc: SpecDocument
    # Files of sources.yaml: the modules, and the document with the clauses.
    file: str
    text: str
    # First part of the key of each entry.
    protocol: str
    module: str
    # Module with the codes of the IEs. A tree of types has no codes.
    codes: Omittable[str] = None
    # Module of the second source.
    reference: str
    message_clause: ClausePrefix
    ie_clause: ClausePrefix
    # Types that carry a message of a different protocol, and that protocol.
    containers: Mapping[str, str] = Field(default_factory=dict)
    messages: NonEmptyTuple[str]


class ASN1Catalog(Contract):
    """The file `content/spec-catalog/generators/asn1.yaml`."""

    schema_version: FirstVersion
    documents: NonEmptyTuple[ASN1Document]


class TableMessage(Contract):
    """One message, and the clause that has its table of IEs."""

    spec_key: MessageType
    clause: ClausePrefix
    # Module and class of the second source, such as `Module.Class`.
    reference: Annotated[str, Field(pattern=r"^\w+\.\w+$")]


class Layer3Document(Contract):
    """One document with the message content tables of layer 3 (TS 24.007)."""

    doc: SpecDocument
    file: str
    protocol: str
    messages: NonEmptyTuple[TableMessage]


class Layer3Catalog(Contract):
    """The file `content/spec-catalog/generators/layer3.yaml`."""

    schema_version: FirstVersion
    documents: NonEmptyTuple[Layer3Document]


# The name in a table of a message, and the name of its type. The document
# has a different spelling in the table of all types.
TypeAliases = Mapping[str, str]


class TLVMessage(TableMessage):
    """One message with a table of IEs that have a type code."""

    # These win over the aliases of the document.
    aliases: TypeAliases = Field(default_factory=dict)


class TLVDocument(Contract):
    """One document with a table of all IE types and a table per message."""

    doc: SpecDocument
    file: str
    protocol: str
    type_clause: ClausePrefix
    aliases: TypeAliases = Field(default_factory=dict)
    messages: NonEmptyTuple[TLVMessage]


class TLVCatalog(Contract):
    """The file `content/spec-catalog/generators/tlv.yaml`."""

    schema_version: FirstVersion
    documents: NonEmptyTuple[TLVDocument]


class AVPCommand(Contract):
    """One command, and the clause that defines it."""

    spec_key: MessageType
    clause: ClausePrefix


class AVPDocument(Contract):
    """One document that defines commands as lists of AVPs."""

    doc: SpecDocument
    file: str
    protocol: str
    # Files that define AVPs which this document uses, best first.
    more: tuple[str, ...] = ()
    # Number of the vendor in the table of AVPs of these files.
    vendor_id: Annotated[int, REFUSE_BOOL]
    # Names of value types that the document has with a wrong spelling.
    value_types: TypeAliases = Field(default_factory=dict)
    messages: NonEmptyTuple[AVPCommand]


class AVPCatalog(Contract):
    """The file `content/spec-catalog/generators/avp.yaml`."""

    schema_version: FirstVersion
    documents: NonEmptyTuple[AVPDocument]


class UnnamedOperations(Contract):
    """Operations that get no name, and the reason.

    Without a list, these are all other operations of the file.
    """

    reason: Annotated[str, Field(min_length=1)]
    # Method and path, such as `GET /items/{itemId}`.
    operations: tuple[str, ...] = ()


class OpenAPIService(Contract):
    """One OpenAPI file, and the network function that has the service."""

    # Files of sources.yaml: the API, and the document with the clauses.
    file: str
    text: Omittable[str] = None
    producer: str
    # Levels to open below an IE. A deeper type has only its name.
    depth: Annotated[int, REFUSE_BOOL, Field(ge=0, le=3)] = 3
    unnamed: tuple[UnnamedOperations, ...] = ()
    # Callbacks of the operations with a name, and the reason of each.
    unnamed_callbacks: Mapping[str, str] = Field(default_factory=dict)


class OpenAPIProblem(Contract):
    """The type that all responses with an error have."""

    file: str
    type: OperationName


class OpenAPICatalog(Contract):
    """The file `content/spec-catalog/generators/openapi.yaml`.

    The names of the operations and of the notifications are in the protocol
    adapter (C.5.4).
    """

    schema_version: FirstVersion
    # File name of the protocol adapter that has the table of operations.
    adapter: str
    services: NonEmptyTuple[OpenAPIService]
    # Media type of a binary part, and the protocol or the message in it.
    parts: Mapping[str, str]
    # The document that has the names of the operations. For a service that it
    # does not describe in full, the titles of another document.
    names: str
    titles: Mapping[str, str] = Field(default_factory=dict)
    problem: OpenAPIProblem


class DifferenceKind(StrEnum):
    """What differs between the spec and the second source."""

    ADDED = "added"
    REMOVED = "removed"
    PRESENCE = "presence"
    TYPE = "type"
    CODE = "code"


class SpecDifference(Contract):
    """One place where a generated entry and the second source differ.

    `ie` is the path of IDs from the message to the IE. It is empty for the
    message itself. `spec` and `reference` are the two values.
    """

    spec_key: MessageType
    ie: str
    kind: DifferenceKind
    spec: str | None = None
    reference: str | None = None


class ExplainedDifferences(Contract):
    """One reason, and all the differences that have it."""

    reason: Annotated[str, Field(min_length=1)]
    differences: NonEmptyTuple[SpecDifference]


class SpecDifferences(Contract):
    """A file `content/spec-catalog/differences/<generator>.yaml`."""

    schema_version: FirstVersion
    # Name and version of the second source.
    reference: str
    explained: tuple[ExplainedDifferences, ...]

    @model_validator(mode="after")
    def _check_differences(self) -> Self:
        items = self.list_differences()
        if len(set(items)) != len(items):
            raise PydanticCustomError(
                "spec_difference", "a difference has two reasons"
            )
        return self

    def list_differences(self) -> list[SpecDifference]:
        """Return the differences of all reasons."""
        return [item for group in self.explained for item in group.differences]
