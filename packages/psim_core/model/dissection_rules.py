"""Rules of S4 and S8: how to find the PDUs of a frame (C.4.5).

The names of protocols and fields are data in `content/adapters/`, so no code
of the core has them (SAD-PSIM-001, principle N5).
"""

from collections.abc import Iterator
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
from psim_core.model.protocol_adapter import FieldName

DISSECTION_RULES_FILE: Final = "adapters/dissection.yaml"


class CipheredHeader(Contract):
    """Header that says that the rest of the PDU is ciphered."""

    header_field: FieldName
    values: NonEmptyTuple[str]
    # Whether the dissector reads on after the header, which is a guess.
    drop_content: bool = False


class PDUProtocol(Contract):
    """A protocol whose messages get a sub index."""

    name: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    message_fields: NonEmptyTuple[FieldName]
    required_field: Omittable[FieldName] = None
    nested_fields: tuple[FieldName, ...] = ()
    is_nested: bool = False
    repeats_layer: bool = False
    ciphered: Omittable[CipheredHeader] = None

    def list_fields(self) -> tuple[str, ...]:
        """Return each field that the rules of the protocol need."""
        return tuple(dict.fromkeys(self._iterate_fields()))

    def _iterate_fields(self) -> Iterator[str]:
        yield from self.message_fields
        if self.required_field is not None:
            yield self.required_field
        if self.ciphered is not None:
            yield self.ciphered.header_field


class DissectionRules(Contract):
    """The file `content/adapters/dissection.yaml`."""

    schema_version: FirstVersion
    protocols: NonEmptyTuple[PDUProtocol]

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
