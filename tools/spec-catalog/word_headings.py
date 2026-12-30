"""The clauses of a 3GPP document: number, title and direction."""

import re
import zipfile
from collections import defaultdict
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from typing import IO, Final
from xml.etree import ElementTree as ET

_WORD: Final = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_HEADING: Final = re.compile(r"Heading[1-9]")
_NUMBER: Final = re.compile(r"([0-9A-Z]+(?:\.[0-9]+[a-z]?)*)\t(.+)")
# TS 36.331 and TS 38.331 have a dash in place of a number.
_NO_NUMBER: Final = re.compile(r"[\u2013\u2014-]\t(.+)")
# The arrow is a character of a symbol font, which _get_text makes "\u2192".
_DIRECTION: Final = re.compile(
    r"Direction:\s*([^\u2192(),]{1,40}?)\s*(?:\u2192|\bto\b)"
    r"\s*([^\u2192(),]{1,40}?)\s*\.?"
)


@dataclass(frozen=True, slots=True)
class Clause:
    """One heading. `number` is that of the clause around it if it has none."""

    number: str
    title: str
    direction: str | None = None


def _get_text(paragraph: ET.Element) -> str:
    parts = {f"{_WORD}tab": "\t", f"{_WORD}noBreakHyphen": "-"}
    parts[f"{_WORD}sym"] = "\u2192"
    text = "".join(
        (item.text or "")
        if item.tag == f"{_WORD}t"
        else parts.get(item.tag, "")
        for item in paragraph.iter()
    )
    return text.replace("\N{NO-BREAK SPACE}", " ").strip()


def _iterate_paragraphs(body: IO[bytes]) -> Iterator[tuple[bool, str]]:
    # The caller compared the SHA-256 of the document with sources.yaml.
    for _, element in ET.iterparse(body):  # noqa: S314
        if element.tag != f"{_WORD}p":
            continue
        style = element.find(f"{_WORD}pPr/{_WORD}pStyle")
        name = "" if style is None else style.get(f"{_WORD}val", "")
        yield _HEADING.fullmatch(name) is not None, _get_text(element)
        element.clear()


def list_clauses(paragraphs: Iterable[tuple[bool, str]]) -> list[Clause]:
    """Return the clauses. Each paragraph says if it is a heading."""
    clauses: list[Clause] = []
    number = ""
    for is_heading, text in paragraphs:
        if is_heading:
            if match := _NUMBER.fullmatch(text):
                number = match[1]
                clauses.append(Clause(number, match[2].strip()))
            elif match := _NO_NUMBER.fullmatch(text):
                clauses.append(Clause(number, match[1].strip()))
        elif (
            clauses
            and clauses[-1].direction is None
            and (match := _DIRECTION.fullmatch(text))
        ):
            direction = f"{match[1]} to {match[2]}"
            clauses[-1] = replace(clauses[-1], direction=direction)
    return clauses


def normalize_name(name: str) -> str:
    """Return the letters and digits only, to compare two spellings."""
    return re.sub(r"[^0-9a-z]", "", name.lower())


class ClauseIndex:
    """Find a clause by the name of a message or of an IE."""

    def __init__(self, clauses: Iterable[Clause]) -> None:
        """Take the clauses of one document."""
        # Titles as the document has them.
        self._titles: set[str] = set()
        self._clauses: dict[str, list[Clause]] = defaultdict(list)
        for clause in clauses:
            self._titles.add(clause.title)
            self._clauses[normalize_name(clause.title)].append(clause)

    def has_title(self, title: str) -> bool:
        """Tell whether a clause has exactly this title."""
        return title in self._titles

    def find(self, name: str, prefix: str) -> Clause | None:
        """Return the one clause below `prefix` with this title.

        Two clauses with the same title give no answer.
        """
        found = [
            clause
            for clause in self._clauses.get(normalize_name(name), [])
            if clause.number == prefix or clause.number.startswith(f"{prefix}.")
        ]
        return found[0] if len(found) == 1 else None


@contextmanager
def _open_paragraphs(document: Path) -> Iterator[Iterator[tuple[bool, str]]]:
    with (
        zipfile.ZipFile(document) as archive,
        archive.open("word/document.xml") as body,
    ):
        yield _iterate_paragraphs(body)


def read_clauses(document: Path) -> ClauseIndex:
    """Return the clauses of one Word file."""
    with _open_paragraphs(document) as paragraphs:
        return ClauseIndex(list_clauses(paragraphs))


def read_text(document: Path) -> str:
    """Return the text of one Word file, one paragraph in each line."""
    with _open_paragraphs(document) as paragraphs:
        return "\n".join(text for _, text in paragraphs)
