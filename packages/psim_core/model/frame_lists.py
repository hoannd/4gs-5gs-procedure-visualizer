"""Rules of S4: divide the lists of values of a frame among its PDUs (C.4.5).

These rules only make S4 faster. A frame that does not fit them is read from
its tree, with the same result. So `adapter_rev` does not cover the file
(ADR-PSIM-030). `make test-component` compares both ways.
"""

from collections.abc import Iterator
from typing import Annotated, Final

from pydantic import Field

from psim_core.model.contract import (
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.protocol_adapter import FieldName

FRAME_LISTS_FILE: Final = "adapters/frame-lists.yaml"

ProtocolName = Annotated[str, Field(pattern=r"^[a-z0-9_-]+$")]


class ListedField(Contract):
    """A field with one value in each PDU of some kinds."""

    name: FieldName
    # Values of the message field. Without any, each PDU has the field.
    kinds: tuple[str, ...] = ()
    # Not each PDU has the field. This is its name in the list of `names`.
    label: Omittable[str] = None


class ListedNames(Contract):
    """The names of all optional fields, as the dissector lists them."""

    # Values of the message field. Only a PDU of these kinds has names.
    kinds: NonEmptyTuple[str]
    name_field: FieldName
    # Each name has one value, which can be empty.
    value_field: FieldName
    # Its value is the number of names in a PDU.
    count_field: FieldName


class ListedBody(Contract):
    """The content of a PDU, which another dissector reads."""

    # Only a PDU with this value has a body.
    end_field: FieldName
    end_value: str
    # A field that a body can have many times, and the layer that has it.
    field: FieldName
    layer: ProtocolName
    # The remark that a part of the body is not decoded.
    remark_field: FieldName


class ProtocolLists(Contract):
    """How to divide the values of a frame among its PDUs, without its tree.

    A PDU has exactly one value of the message field, which is its kind.
    """

    name: ProtocolName
    fields: NonEmptyTuple[ListedField]
    names: ListedNames
    body: ListedBody

    def list_fields(self) -> tuple[str, ...]:
        """Return each field that these rules need."""
        return (
            *(field.name for field in self.fields),
            self.names.name_field,
            self.names.value_field,
            self.names.count_field,
            self.body.end_field,
            self.body.field,
            self.body.remark_field,
        )


class FrameLists(Contract):
    """The file `content/adapters/frame-lists.yaml`."""

    schema_version: FirstVersion
    protocols: tuple[ProtocolLists, ...] = ()

    def find_protocol(self, name: str) -> ProtocolLists | None:
        """Return the rules of a protocol, or None."""
        return next((p for p in self.protocols if p.name == name), None)

    def list_fields(self) -> Iterator[str]:
        """Return each field that the rules need."""
        for protocol in self.protocols:
            yield from protocol.list_fields()
