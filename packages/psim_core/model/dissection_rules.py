"""Rules of S4 and S8: how to find the PDUs of a frame (C.4.5).

The names of protocols and fields are data in `content/adapters/`, so no code
of the core has them (SAD-PSIM-001, principle N5).
"""

from collections.abc import Callable, Iterable, Iterator
from functools import cached_property
from typing import Annotated, Final, Self

from pydantic import Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import (
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.message_detail import TextFormat
from psim_core.model.protocol_adapter import FieldName

DISSECTION_RULES_FILE: Final = "adapters/dissection.yaml"


class CipheredHeader(Contract):
    """Header that says that the rest of the PDU is ciphered."""

    header_field: FieldName
    values: NonEmptyTuple[str]
    # Whether the dissector reads on after the header, which is a guess.
    drop_content: bool = False
    # Whether a layer of the protocol inside another one is a container that
    # can be ciphered. No header says so, and S3 knows it (ADR-PSIM-052).
    guards_inner_layer: bool = False
    # The bytes that nobody can read, when the dissector shows them itself.
    content_field: Omittable[FieldName] = None


class NumberedElements(Contract):
    """Numbers of the information elements that the dissector can name."""

    field: FieldName
    # The dissector knows each number from 0 to this one.
    last: Annotated[int, Field(ge=0)]


class UnknownElements(Contract):
    """How the dissector shows an information element without a name."""

    remarks: tuple[FieldName, ...] = ()
    # Some dissectors make no remark, and only show the number.
    numbers: Omittable[NumberedElements] = None

    @model_validator(mode="after")
    def _check_content(self) -> Self:
        if not self.remarks and self.numbers is None:
            raise PydanticCustomError(
                "unknown_elements", "give remarks, numbers or both"
            )
        return self

    def are_in(self, read: Callable[[str], Iterable[str]]) -> bool:
        """Tell whether a message has such an element.

        Args:
            read: Returns the values of a field in the message.
        """
        if any(any(True for _ in read(name)) for name in self.remarks):
            return True
        return self.numbers is not None and any(
            int(value) > self.numbers.last for value in read(self.numbers.field)
        )


class PDUProtocol(Contract):
    """A protocol whose messages get a sub index."""

    name: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    message_fields: NonEmptyTuple[FieldName]
    required_field: Omittable[FieldName] = None
    nested_fields: tuple[FieldName, ...] = ()
    is_nested: bool = False
    repeats_layer: bool = False
    ciphered: Omittable[CipheredHeader] = None
    unknown: Omittable[UnknownElements] = None

    def list_fields(self) -> tuple[str, ...]:
        """Return each field that the rules of the protocol need."""
        return tuple(dict.fromkeys(self._iterate_fields()))

    def _iterate_fields(self) -> Iterator[str]:
        yield from self.message_fields
        if self.required_field is not None:
            yield self.required_field
        if self.ciphered is not None:
            yield self.ciphered.header_field
        if self.unknown is not None:
            yield from self.unknown.remarks
            if self.unknown.numbers is not None:
                yield self.unknown.numbers.field


class TextBodyRule(Contract):
    """A node whose bytes are a text that people read."""

    field: FieldName
    format: TextFormat


class DissectionRules(Contract):
    """The file `content/adapters/dissection.yaml`."""

    schema_version: FirstVersion
    protocols: NonEmptyTuple[PDUProtocol]
    # Fields with the number of the frame that carried a part of a block.
    fragment_fields: tuple[FieldName, ...] = ()
    text_bodies: tuple[TextBodyRule, ...] = ()

    @model_validator(mode="after")
    def _check_names(self) -> Self:
        names = [protocol.name for protocol in self.protocols]
        if len(set(names)) != len(names):
            raise PydanticCustomError(
                "unique_protocol", "a protocol occurs twice"
            )
        return self

    def find_protocol(self, name: str) -> PDUProtocol | None:
        """Return the rules of a protocol, or None for another layer."""
        return self._by_name.get(name)

    # S4 asks for each layer of each frame.
    @cached_property
    def _by_name(self) -> dict[str, PDUProtocol]:
        return {protocol.name: protocol for protocol in self.protocols}
