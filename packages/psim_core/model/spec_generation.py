"""What the generators of the Message Spec Catalog need (D.5.6).

A generator reads a 3GPP file that stays outside the repository. These files
say which messages it makes, and why a result differs from a second source.
"""

from enum import StrEnum
from typing import Annotated, Self

from pydantic import Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.content_values import SpecDocument
from psim_core.model.contract import (
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.identifiers import MessageType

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
