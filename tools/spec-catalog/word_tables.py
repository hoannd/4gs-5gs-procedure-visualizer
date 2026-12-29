"""Headings, paragraphs and tables of a Word file, in their order."""

import re
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Final
from xml.etree import ElementTree as ET

from psim_core.model.errors import PsimError

_WORD: Final = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_VALUE: Final = f"{_WORD}val"
_PARAGRAPH: Final = f"{_WORD}p"
_TABLE: Final = f"{_WORD}tbl"
_CHARACTERS: Final = {
    f"{_WORD}tab": "\t",
    f"{_WORD}br": " ",
    f"{_WORD}noBreakHyphen": "-",
}
_HEADING_STYLE: Final = re.compile(r"[Hh]eading (?P<level>\d)")
_HEADING: Final = re.compile(
    r"(?P<clause>[A-Z0-9][A-Za-z0-9.]*)\t(?P<title>.+)"
)


_NOT_IN_ID: Final = re.compile(r"[^A-Za-z0-9]+")


def create_ie_id(name: str) -> str:
    """Return the ID of an IE: its name with hyphens between the words."""
    text = name.replace("'", "").replace("\N{RIGHT SINGLE QUOTATION MARK}", "")
    return _NOT_IN_ID.sub("-", text).strip("-")


class SpecTableError(PsimError):
    """A document does not have the table that a message needs."""


@dataclass(frozen=True, slots=True)
class Heading:
    """Number and title of a clause. Level 1 is the highest."""

    clause: str
    title: str
    level: int


@dataclass(frozen=True, slots=True)
class Cell:
    """Paragraphs of a cell. A continued cell belongs to the cell above."""

    lines: tuple[str, ...]
    is_continued: bool = False

    @property
    def text(self) -> str:
        """Return the paragraphs as one line."""
        return " ".join(self.lines)


@dataclass(frozen=True, slots=True)
class Table:
    """Rows of a table. A row can have fewer cells than the header."""

    rows: tuple[tuple[Cell, ...], ...]


type Block = Heading | str | Table


def iterate_blocks(document: Path) -> Iterator[Block]:
    """Return the parts of the document. A string is a paragraph."""
    # The caller compared the SHA-256 of the document with sources.yaml, so
    # the XML is the known file from 3GPP.
    with zipfile.ZipFile(document) as archive:
        styles = ET.fromstring(archive.read("word/styles.xml"))  # noqa: S314
        root = ET.fromstring(archive.read("word/document.xml"))  # noqa: S314
    levels = _map_heading_levels(styles)
    body = root.find(f"{_WORD}body")
    for element in body if body is not None else ():
        if element.tag == _TABLE:
            yield _read_table(element)
        elif element.tag == _PARAGRAPH and (text := _read_text(element)):
            style = element.find(f"{_WORD}pPr/{_WORD}pStyle")
            name = style.get(_VALUE) if style is not None else None
            level = levels.get(name)
            match = _HEADING.fullmatch(text) if level is not None else None
            if match is None or level is None:
                yield text
            else:
                yield Heading(match["clause"], match["title"], level)


def _map_heading_levels(styles: ET.Element) -> dict[str | None, int]:
    levels: dict[str | None, int] = {}
    for style in styles.iter(f"{_WORD}style"):
        name = style.find(f"{_WORD}name")
        text = (name.get(_VALUE) or "") if name is not None else ""
        if match := _HEADING_STYLE.fullmatch(text):
            levels[style.get(f"{_WORD}styleId")] = int(match["level"])
    return levels


def _read_text(paragraph: ET.Element) -> str:
    text = "".join(
        (part.text or "")
        if part.tag == f"{_WORD}t"
        else _CHARACTERS.get(part.tag, "")
        for part in paragraph.iter()
    )
    return text.replace("\N{NO-BREAK SPACE}", " ").strip()


def _read_table(table: ET.Element) -> Table:
    return Table(
        tuple(
            tuple(_read_cell(cell) for cell in row.findall(f"{_WORD}tc"))
            for row in table.findall(f"{_WORD}tr")
        )
    )


def _read_cell(cell: ET.Element) -> Cell:
    merge = cell.find(f"{_WORD}tcPr/{_WORD}vMerge")
    lines = (_read_text(item) for item in cell.iter(_PARAGRAPH))
    return Cell(
        tuple(line for line in lines if line),
        # Word writes "restart" in the first cell of a group only.
        is_continued=merge is not None and merge.get(_VALUE) != "restart",
    )
