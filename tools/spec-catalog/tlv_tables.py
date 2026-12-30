"""IE tables of GTPv2-C and PFCP (SAD-PSIM-001, D.5.5).

Both documents use the same form. One table has the IEs of a message. A
grouped IE has a table of its own, with the type of the IE above the header.
"""

import re
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from typing import Final, Literal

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
type _Rows = tuple[tuple[Cell, ...], ...]

_FIRST_HEADER: Final = "information element"
_INSTANCE_HEADER: Final = "ins."
# The highest place of a header: the rows above it name the grouped IE.
_HEADER_ROWS: Final = 6
_NAME, _PRESENCE, _COMMENT = 0, 1, 2
_MINIMUM_CELLS: Final = 4
_CAPTION: Final = re.compile(
    r".*?Table (?P<number>\d[\dA-Z.]*(?:-\d+)?)\.?:?\s*(?P<title>.+)"
)
# Examples: Bearer Context IE Type = 93 (decimal), Aggregated URRs = 118
_GROUP: Final = re.compile(
    r"(?P<name>.+?)\s*(?:IE)?\s*(?:Type)?\s*=\s*(?P<code>\w+)\s*(?:\(decimal\))?"
)
_GROUP_TITLE_END: Final = re.compile(r"\s(?:IE\s)?(?:within|with|in)\s.*|\sIE$")
_NOTE: Final = re.compile(r"\s*\((?:see )?NOTE[^)]*\)", re.IGNORECASE)
_NOT_IN_WORD: Final = re.compile(r"[^a-z0-9]+")
_FULL_NAME: Final = re.compile(r"(?P<name>.+?)\s*\((?P<short>[^()]+)\)")
# Examples: Variable Length / 8.3, Extendable / Table 7.5.2.2-1. Some places
# say "Clause" for a table, or give a table without its last number.
_PLACE: Final = re.compile(
    r"[^/]*/\s*(?:(?P<word>Table|[Cc]lause)\s)?"
    r"(?P<number>\d+(?:\.\d+)+[A-Z]*(?:-\d+)?)"
    r"(?:, Table .*)?"
)
_SAME_IES: Final = re.compile(
    r"Same IEs and requirements as defined in Table (?P<number>\S+?)\.?"
)
_LARGEST_DEPTH: Final = 8


@dataclass(frozen=True, slots=True)
class _IETable:
    """One table. A table without a group type has the IEs of a message."""

    number: str
    title: str
    clause: str
    has_instance: bool
    rows: _Rows
    group: str | None = None
    group_code: str | None = None

    @property
    def group_words(self) -> set[str]:
        """Return the words that say which IE has this table."""
        return _split_words(_GROUP_TITLE_END.sub("", self.title))


@dataclass(slots=True)
class _Clause:
    """The tables in the clause of one message."""

    title: str
    level: int
    tables: list[_IETable] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class _IEType:
    """Code of a type, and the clause or the table that defines it."""

    code: int
    clause: str | None
    table: str | None


@dataclass(frozen=True, slots=True)
class TlvMessage:
    """One message, as the document gives it."""

    title: str
    ies: tuple[SpecIE, ...]


def _create_type(code: int, text: str) -> _IEType:
    """Return the type. The text names a clause or a table."""
    place = _PLACE.fullmatch(text)
    if place is None:
        return _IEType(code, clause=None, table=None)
    number = place["number"]
    if "-" in number:
        return _IEType(code, clause=None, table=number)
    if place["word"] == "Table":
        return _IEType(code, clause=None, table=f"{number}-1")
    return _IEType(code, clause=number, table=None)


def _normalize(name: str) -> str:
    return _NOT_IN_WORD.sub(" ", _NOTE.sub("", name).lower()).strip()


def _split_words(name: str) -> set[str]:
    return {word.removesuffix("s") for word in _normalize(name).split()}


class IETypes:
    """Codes of the IE types, by the names that the tables use."""

    def __init__(self, table: Table, aliases: Mapping[str, str]) -> None:
        """Read the table of all types. An alias gives the name in it."""
        self._types: dict[str, set[_IEType]] = {}
        for row in table.rows[1:]:
            # The other rows are ranges, spare values and notes.
            if len(row) < _COMMENT + 1 or not row[0].text.isdigit():
                continue
            kind = _create_type(int(row[0].text), row[_COMMENT].text)
            name = row[1].text
            names = {_normalize(name)}
            if match := _FULL_NAME.fullmatch(name):
                names |= {_normalize(match["name"]), _normalize(match["short"])}
            for item in names:
                self._types.setdefault(item, set()).add(kind)
        self._aliases = {
            _normalize(alias): _normalize(name)
            for alias, name in aliases.items()
        }
        for alias, name in aliases.items():
            if len(self._types.get(_normalize(name), ())) != 1:
                raise SpecTableError(f"alias {alias!r}: no one type {name!r}")

    def find(
        self, name: str, aliases: Mapping[str, str] | None = None
    ) -> _IEType | None:
        """Return the type, or nothing if no type or many have the name."""
        key = _normalize(name)
        for alias, target in (aliases or {}).items():
            if _normalize(alias) == key:
                key = _normalize(target)
        found = self._types.get(self._aliases.get(key, key), set())
        return next(iter(found)) if len(found) == 1 else None


class TlvDocument:
    """All IE tables of one document."""

    def __init__(self, blocks: Iterable[Block], types: IETypes) -> None:
        """Read the tables. The types come from the same document."""
        self._types = types
        self._clauses: dict[str, _Clause] = {}
        self._tables: dict[str, _IETable] = {}
        open_clauses: list[_Clause] = []
        caption = ""
        clause = ""
        for block in blocks:
            match block:
                case Heading(clause, title, level):
                    open_clauses = [
                        item for item in open_clauses if item.level < level
                    ]
                    open_clauses.append(_Clause(title, level))
                    self._clauses[clause] = open_clauses[-1]
                case Table():
                    table = _read_table(block, caption, clause)
                    if table is not None:
                        self._tables.setdefault(table.number, table)
                        for item in open_clauses:
                            item.tables.append(table)
                case _:
                    caption = block

    def read_message(
        self, clause: str, aliases: Mapping[str, str]
    ) -> TlvMessage:
        """Return the message of a clause.

        Raises:
            SpecTableError: The clause has no table, or a type has no code.
        """
        place = self._clauses.get(clause)
        tables = place.tables if place is not None else []
        main = next((item for item in tables if item.group is None), None)
        if place is None or main is None:
            raise SpecTableError(f"clause {clause} has no table of IEs")
        groups = [item for item in tables if item.group is not None]
        reader = _MessageReader(self._types, aliases, groups, self._tables)
        try:
            return TlvMessage(place.title, reader.create_ies(main, ()))
        except SpecTableError as err:
            raise SpecTableError(f"clause {clause}: {err}") from err


def find_table(blocks: Iterable[Block], clause: str) -> Table:
    """Return the first table of a clause.

    Raises:
        SpecTableError: The clause has no table.
    """
    is_open = False
    for block in blocks:
        if isinstance(block, Heading):
            is_open = block.clause == clause
        elif isinstance(block, Table) and is_open:
            return block
    raise SpecTableError(f"clause {clause} has no table")


def _read_table(table: Table, caption: str, clause: str) -> _IETable | None:
    index = next(
        (
            number
            for number, row in enumerate(table.rows[:_HEADER_ROWS])
            if row and row[0].text.lower().startswith(_FIRST_HEADER)
        ),
        None,
    )
    match = _CAPTION.fullmatch(caption)
    if index is None or match is None:
        return None
    above = (cell.text for row in table.rows[:index] for cell in row)
    matches = (_GROUP.fullmatch(text) for text in above)
    group = next((item for item in matches if item is not None), None)
    return _IETable(
        number=match["number"],
        title=match["title"],
        clause=clause,
        has_instance=table.rows[index][-1].text.lower() == _INSTANCE_HEADER,
        rows=table.rows[index + 1 :],
        group=group["name"] if group else None,
        group_code=group["code"] if group else None,
    )


@dataclass(frozen=True, slots=True)
class _MessageReader:
    """The parts that all IEs of one message need."""

    types: IETypes
    aliases: Mapping[str, str]
    groups: list[_IETable]
    tables: Mapping[str, _IETable]

    def create_ies(
        self, table: _IETable, parents: tuple[str, ...]
    ) -> tuple[SpecIE, ...]:
        for row in table.rows:
            match = _SAME_IES.fullmatch(row[0].text) if row else None
            if match is not None and match["number"] in self.tables:
                same = self.tables[match["number"]]
                return self.create_ies(same, (*parents, table.number))
        ies: list[SpecIE] = []
        for rows in _group_rows(table.rows):
            ie = self._create_ie(rows, table, (*parents, table.number))
            count = sum(other.id == ie.id for other in ies)
            if count:
                ie = ie.model_copy(update={"id": f"{ie.id}-{count + 1}"})
            ies.append(ie)
        return tuple(ies)

    def _create_ie(
        self, rows: _Rows, table: _IETable, parents: tuple[str, ...]
    ) -> SpecIE:
        first = rows[0]
        name = first[_NAME].text
        type_name = first[-2 if table.has_instance else -1].text or name
        if name.lower() == type_name.lower():
            name = type_name  # The same words, in the spelling of the type.
        kind = self.types.find(type_name, self.aliases)
        if kind is None:
            raise SpecTableError(
                f"table {table.number}: no code for {type_name!r} of {name!r}"
            )
        attrs = {"ie_type": kind.code}
        if table.has_instance and first[-1].text.isdigit():
            attrs["instance"] = int(first[-1].text)
        presence = _read_presence(rows)
        group = self._find_group(name, kind)
        if group is not None and group.number in parents:
            group = None
        return SpecIE(
            id=create_ie_id(name),
            name=name,
            presence=presence,
            type=_NOTE.sub("", type_name),
            ref=group.clause if group is not None else kind.clause,
            condition=f"Table {table.number}" if presence == "C" else None,
            attrs=SpecIEAttributes.model_validate(attrs),
            children=self.create_ies(group, parents) if group else (),
        )

    def _find_group(self, name: str, kind: _IEType) -> _IETable | None:
        choices = [
            table
            for table in self.groups
            if self._get_group_code(table) == kind.code
        ]
        if len(choices) > 1:
            words = _split_words(name)
            choices = [item for item in choices if item.group_words <= words]
            if len(choices) != 1:
                numbers = ", ".join(item.number for item in choices)
                raise SpecTableError(f"{name!r} has the tables [{numbers}]")
        if choices:
            return choices[0]
        return self.tables.get(kind.table) if kind.table is not None else None

    def _get_group_code(self, table: _IETable) -> int | None:
        # The name is better: some tables have the code of a different type.
        kind = self.types.find(table.group or "", self.aliases)
        if kind is not None:
            return kind.code
        code = table.group_code or ""
        return int(code) if code.isdigit() else None


def _group_rows(rows: _Rows) -> Iterator[_Rows]:
    """Return the rows of each IE. An IE has one row for each condition."""
    group: list[tuple[Cell, ...]] = []
    for row in rows:
        if len(row) < _MINIMUM_CELLS:
            continue  # A note below the IEs.
        if row[_NAME].text and group:
            yield tuple(group)
            group = []
        if row[_NAME].text or group:
            group.append(row)
    if group:
        yield tuple(group)


def _read_presence(rows: _Rows) -> Presence:
    """Return one presence for all conditions of an IE.

    An IE that is mandatory in one condition and not in all is conditional.
    A row that has only a condition is conditional too.
    """
    found = {
        row[_PRESENCE].text or "C"
        for row in rows
        if row[_PRESENCE].text or row[_COMMENT].text
    }
    if found == {"M"}:
        return "M"
    if found == {"O"}:
        return "O"
    if not found or not found <= {"M", "O", "C", "CO"}:
        raise SpecTableError(
            f"{rows[0][_NAME].text!r} has the presence {sorted(found)}"
        )
    return "C"
