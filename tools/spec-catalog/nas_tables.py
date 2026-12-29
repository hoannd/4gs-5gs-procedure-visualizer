"""Message content tables of the NAS documents (SAD-PSIM-001, D.5.2)."""

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Final, Literal, cast

from psim_core.model.spec_entry import SpecIE, SpecIEAttributes
from word_tables import (
    Block,
    Cell,
    Heading,
    SpecTableError,
    Table,
    create_ie_id,
)

type Presence = Literal["M", "O", "C"]

_HEADER: Final = (
    "iei",
    "information element",
    "type/reference",
    "presence",
    "format",
    "length",
)
# The clause of a type is the last word of the cell.
_TYPE: Final = re.compile(r"(?P<type>.+) (?P<clause>\d+(?:\.\d+)+[A-Za-z]*)")
_DIRECTION: Final = re.compile(r"Direction:\s*(?P<direction>.+)")


@dataclass(slots=True)
class _Clause:
    """Parts of one message that are in different places of its clause."""

    title: str
    level: int
    direction: str | None = None
    clauses_by_title: dict[str, str] = field(default_factory=dict)
    tables_by_clause: dict[str, Table] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class NasMessage:
    """One message, as the document gives it."""

    title: str
    direction: str
    ies: tuple[SpecIE, ...]


def read_nas_messages(
    blocks: Iterable[Block], clauses: Iterable[str]
) -> dict[str, NasMessage]:
    """Return the message of each clause.

    Raises:
        SpecTableError: A clause is absent, or its table has a new form.
    """
    wanted = list(clauses)
    found: dict[str, _Clause] = {}
    place: _Clause | None = None
    current = ""
    for block in blocks:
        match block:
            case Heading(clause, title, level):
                current = clause
                # The level says what is in the clause of the message. The
                # number does not: TS 24.501 has a wrong one below 8.2.27.
                if clause in wanted:
                    place = found[clause] = _Clause(title, level)
                elif place is not None and level <= place.level:
                    place = None
                if place is not None:
                    place.clauses_by_title.setdefault(title, clause)
            case Table() if place is not None and _is_content_table(block):
                if current in place.tables_by_clause:
                    raise SpecTableError(f"clause {current} has two tables")
                place.tables_by_clause[current] = block
            case str() if place is not None and place.direction is None:
                if match_ := _DIRECTION.fullmatch(block):
                    place.direction = match_["direction"]
            case _:
                pass
    return {clause: _create_message(clause, found) for clause in wanted}


def _is_content_table(table: Table) -> bool:
    header = tuple(cell.text.lower() for cell in table.rows[0])
    return header == _HEADER


def _create_message(clause: str, found: dict[str, _Clause]) -> NasMessage:
    place = found.get(clause)
    if place is None or not place.tables_by_clause or place.direction is None:
        raise SpecTableError(f"clause {clause} has no message content table")
    # The first table is the message. Each other table is the content of the
    # IE that its clause explains.
    first, *others = place.tables_by_clause
    try:
        ies = _create_ies(place, first)
        for other in others:
            ies = _add_children(ies, place, other)
    except SpecTableError as err:
        raise SpecTableError(f"clause {clause}: {err}") from err
    return NasMessage(place.title, place.direction, ies)


def _add_children(
    ies: tuple[SpecIE, ...], place: _Clause, clause: str
) -> tuple[SpecIE, ...]:
    parents = [
        ie
        for ie in ies
        if clause.startswith(f"{place.clauses_by_title.get(ie.name)}.")
    ]
    if len(parents) != 1:
        raise SpecTableError(f"no IE has the table of clause {clause}")
    children = _create_ies(place, clause)
    return tuple(
        ie.model_copy(update={"children": children}) if ie in parents else ie
        for ie in ies
    )


def _create_ies(place: _Clause, clause: str) -> tuple[SpecIE, ...]:
    # A row with one cell is a note below the IEs.
    rows = [row for row in place.tables_by_clause[clause].rows if len(row) > 1]
    ies: list[SpecIE] = []
    for row in rows[1:]:
        ie = _create_ie(row, place)
        # A spare half octet can occur two times in one message.
        count = sum(other.name == ie.name for other in ies)
        if count:
            ie = ie.model_copy(update={"id": f"{ie.id}-{count + 1}"})
        ies.append(ie)
    return tuple(ies)


def _create_ie(row: tuple[Cell, ...], place: _Clause) -> SpecIE:
    if len(row) != len(_HEADER):
        raise SpecTableError(f"a row has {len(row)} cells")
    iei, name, kind, presence, form, length = (cell.text for cell in row)
    match = _TYPE.fullmatch(kind)
    if match is None or presence not in {"M", "O", "C"} or not form:
        raise SpecTableError(f"the row of {name!r} has a new form")
    if (presence == "M") != (iei == ""):
        raise SpecTableError(f"{name!r} has {presence} and the IEI {iei!r}")
    condition = None
    if presence == "C":
        if name not in place.clauses_by_title:
            raise SpecTableError(f"no clause has the condition of {name!r}")
        condition = f"clause {place.clauses_by_title[name]}"
    attrs = {"format": form, "length": length} | ({"iei": iei} if iei else {})
    return SpecIE(
        id=create_ie_id(name),
        name=name,
        presence=cast("Presence", presence),
        type=match["type"],
        ref=match["clause"],
        condition=condition,
        attrs=SpecIEAttributes.model_validate(attrs),
    )
