"""Spec Entry: the structure of one type of message (Z.2.6)."""

from typing import Annotated, Literal

from pydantic import AwareDatetime, ConfigDict, Field

from psim_core.model.contract import (
    REFUSE_BOOL,
    Contract,
    FirstVersion,
    Omittable,
)
from psim_core.model.identifiers import MessageType

_Integer = Annotated[int, REFUSE_BOOL]


class SpecIEAttributes(Contract):
    """Properties that only some protocols have (table Z2-3)."""

    model_config = ConfigDict(extra="allow")

    iei: Omittable[str] = None
    format: Omittable[str] = None
    length: Omittable[str] = None
    ie_id: Omittable[_Integer] = None
    criticality: Omittable[Literal["reject", "ignore", "notify"]] = None
    json_type: Omittable[str] = None
    instance: Omittable[_Integer] = None
    ie_type: Omittable[_Integer] = None


class SpecIE(Contract):
    """One IE. `presence` is mandatory, optional or conditional."""

    id: str
    name: str
    presence: Literal["M", "O", "C"]
    type: str | None = None
    ref: str | None = None
    condition: str | None = None
    attrs: Omittable[SpecIEAttributes] = None
    field_hints: tuple[str, ...] = ()
    children: tuple[SpecIE, ...] = ()

    def list_names(self) -> list[str]:
        """Return the name of the IE and of all IEs inside it."""
        return [
            self.name,
            *(name for child in self.children for name in child.list_names()),
        ]


class SpecSource(Contract):
    """Document from which the entry comes."""

    doc: str
    version: str
    clause: str | None = None
    kind: Literal["ie_table", "asn1", "openapi", "manual"]
    file: str | None = None


class SpecGeneration(Contract):
    """Who made the entry, and whether a person compared it."""

    tool_rev: str
    at: AwareDatetime
    reviewed: bool


class SpecEntry(Contract):
    """Structure of one type of message. It has no text of the spec."""

    schema_version: FirstVersion
    spec_key: MessageType
    protocol: str
    name: str
    release: Annotated[str, Field(pattern=r"^Rel-[0-9]+$")]
    direction: str | None = None
    source: SpecSource
    ies: tuple[SpecIE, ...]
    generated: SpecGeneration

    def list_ie_names(self) -> set[str]:
        """Return the names of all IEs, at every depth."""
        return {name for ie in self.ies for name in ie.list_names()}


class IndexedSpecEntry(Contract):
    """Line of the index of the catalog."""

    spec_key: MessageType
    name: str
    path: str
    reviewed: bool


class SpecIndex(Contract):
    """The file `spec/<content_rev>/index.json`."""

    schema_version: FirstVersion
    content_rev: str
    entries: tuple[IndexedSpecEntry, ...]
