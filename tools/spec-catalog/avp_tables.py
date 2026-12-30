"""Commands and AVPs of the Diameter documents (SAD-PSIM-001, D.5.5).

A document defines a command as a list of AVPs, and an AVP that is a group in
the same way. A table gives the code and the type of the AVPs.
"""

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Final, Self

from word_tables import Block, Heading, SpecTableError, Table

_NAME: Final = r"\w+(?:-\s?\w+)*"
# Example: <Name> ::= < Diameter Header: 316, REQ, PXY, 16777251 >
_DEFINITION: Final = re.compile(
    r"<?\s*(?P<name>\w[\w -]*?)\s*>?\s*::=\s*<\s*"
    r"(?P<kind>Diameter|AVP) [Hh]eader:\s*(?P<code>\d+)[^>]*>"
)
_PART: Final = re.compile(
    r"(?P<repeat>\d*\s*\*\s*\d*|\d+)?\s*"
    rf"(?:<\s*(?P<fixed>{_NAME})\s*>"
    rf"|\{{\s*(?P<required>{_NAME})\s*\}}"
    rf"|\[\s*(?P<optional>{_NAME})\s*\])"
)
_COMMENT: Final = re.compile(r"\s*;.*")
_PART_START: Final = re.compile(r"[\d*\s]*[<{\[]")
# "AVP" is the place of any AVP that the document does not name.
_ANY_AVP: Final = "AVP"
_HEADER: Final = ("attribute name", "avp code", "clause defined", "value type")


@dataclass(frozen=True, slots=True)
class Part:
    """One AVP in a definition. `repeat` is as in the document, such as `*`."""

    name: str
    is_mandatory: bool
    repeat: str | None


@dataclass(slots=True)
class Definition:
    """A command, or an AVP that is a group."""

    name: str
    code: int
    clause: str
    title: str
    parts: list[Part] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class AVPType:
    """One line of the table of AVPs."""

    code: int
    clause: str
    value_type: str


@dataclass(frozen=True, slots=True)
class AVPDefinitions:
    """All definitions of one document."""

    commands: Mapping[str, Definition]
    groups: Mapping[str, Definition]
    types: Mapping[str, AVPType]

    @classmethod
    def read(cls, blocks: Iterable[Block]) -> Self:
        """Read the definitions, and the tables of the AVPs."""
        commands: dict[str, Definition] = {}
        groups: dict[str, Definition] = {}
        types: dict[str, AVPType] = {}
        place = Heading("", "", 1)
        current: Definition | None = None
        for block in blocks:
            if isinstance(block, Heading):
                place, current = block, None
            elif isinstance(block, Table):
                current = None
                for name, kind in _read_types(block):
                    types.setdefault(name, kind)
            elif match := _DEFINITION.match(block):
                current = Definition(
                    match["name"].replace(" ", "-"),
                    int(match["code"]),
                    place.clause,
                    place.title,
                )
                if match["kind"] == "Diameter":
                    commands.setdefault(place.clause, current)
                else:
                    groups.setdefault(current.name, current)
                if not _add_parts(current, block[match.end() :]):
                    current = None
            elif current is not None and not _add_parts(current, block):
                current = None
        return cls(commands, groups, types)

    def get_command(self, clause: str) -> Definition:
        """Return the first command of a clause.

        Raises:
            SpecTableError: The clause has no command.
        """
        found = self.commands.get(clause)
        if found is None or not found.parts:
            raise SpecTableError(f"clause {clause} has no command")
        return found


def _add_parts(definition: Definition, text: str) -> bool:
    """Add the AVPs of a paragraph. Tell if it has nothing else.

    Raises:
        SpecTableError: The paragraph starts as an AVP, and has a new form.
    """
    text = _COMMENT.sub("", text).strip()
    if _PART.sub("", text).strip():
        if _PART_START.match(text):
            raise SpecTableError(f"{definition.name}: no AVP in {text!r}")
        return False
    for match in _PART.finditer(text):
        name = match["fixed"] or match["required"] or match["optional"]
        name = re.sub(r"\s", "", name)
        if name != _ANY_AVP:
            is_mandatory = match["optional"] is None
            repeat = re.sub(r"\s", "", match["repeat"] or "") or None
            definition.parts.append(Part(name, is_mandatory, repeat))
    return True


def _read_types(table: Table) -> list[tuple[str, AVPType]]:
    columns = len(_HEADER)
    start = next(
        (
            index
            for index, row in enumerate(table.rows)
            if len(row) >= columns
            and all(
                cell.text.lower().startswith(name)
                for cell, name in zip(row, _HEADER, strict=False)
            )
        ),
        None,
    )
    if start is None:
        return []
    result = []
    for row in table.rows[start + 1 :]:
        if len(row) < columns or not row[1].text.isdigit():
            continue  # A note, or a second line of the header.
        name, code, clause, value_type = (cell.text for cell in row[:columns])
        result.append((name, AVPType(int(code), clause, value_type)))
    return result
