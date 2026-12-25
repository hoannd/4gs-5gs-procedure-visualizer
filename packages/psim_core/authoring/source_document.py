"""Data of one content file, with the line of each value."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from pydantic import JsonValue

from psim_core.model.errors import InputDataError

type Location = tuple[str | int, ...]


class ContentSyntaxError(InputDataError):
    """A content file cannot be read as data."""

    def __init__(self, message: str, line: int) -> None:
        """Take the reason and the line where the reader stopped."""
        super().__init__(message)
        self.line = line


@dataclass(frozen=True, slots=True)
class SourceDocument:
    """One file as lists and dictionaries."""

    path: PurePosixPath
    value: JsonValue
    lines: Mapping[Location, int] = field(default_factory=dict)

    def find_line(self, location: Location) -> int:
        """Return the line of a value, or of the nearest parent it has.

        A part of the location that is not in the file is left out. Pydantic
        adds such parts, for example the kind of a step.
        """
        found: Location = ()
        for part in location:
            if (*found, part) in self.lines:
                found = (*found, part)
        return self.lines.get(found, 1)
