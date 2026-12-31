"""Spec Entries of the content directory, on a local disk."""

from collections.abc import Sequence
from pathlib import Path
from typing import Final

from psim_adapters.input_files import read_input_file
from psim_core.authoring.spec_overrides import apply_override
from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import MessageType
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_match_rules import (
    SPEC_MATCH_RULES_FILE,
    SpecMatchRules,
)
from psim_core.model.spec_override import SpecOverride

# An entry is in only one of the two: made by a generator, or by a person.
_ENTRY_DIRECTORIES: Final = ("generated", "entries")
_OVERRIDES: Final = "overrides"


class FilesystemSpecEntriesAdapter:
    """Adapter of ForRetrievingSpecEntries.

    It keeps what it read, because one trace has many messages of one type
    and the largest entry takes two seconds.
    """

    def __init__(self, content_dir: Path) -> None:
        """Use the content directory, such as `content/`."""
        self._content_dir = content_dir
        self._catalog_dir = content_dir / "spec-catalog"
        self._entries: dict[MessageType, Sequence[SpecEntry]] = {}

    def retrieve_rules(self) -> SpecMatchRules:
        """Read the file with the rules."""
        return read_input_file(
            self._content_dir / SPEC_MATCH_RULES_FILE, SpecMatchRules
        )

    def retrieve_entries(self, msg_type: MessageType) -> Sequence[SpecEntry]:
        """Read the entry of the type, or else those of its forms."""
        if msg_type not in self._entries:
            self._entries[msg_type] = self._read_entries(msg_type)
        return self._entries[msg_type]

    def _read_entries(self, msg_type: MessageType) -> Sequence[SpecEntry]:
        for pattern in (f"{msg_type}.yaml", f"{msg_type}.*.yaml"):
            paths = sorted(
                path
                for directory in _ENTRY_DIRECTORIES
                for path in (self._catalog_dir / directory).glob(pattern)
            )
            if paths:
                return tuple(map(self._read_entry, paths))
        return ()

    def _read_entry(self, path: Path) -> SpecEntry:
        entry = read_input_file(path, SpecEntry)
        override_path = self._catalog_dir / _OVERRIDES / path.name
        if not override_path.exists():
            return entry
        override = read_input_file(override_path, SpecOverride)
        result, faults = apply_override(entry, override)
        if faults:
            raise InputDataError(
                f"{override_path} does not fit its entry: {faults[0].message}"
            )
        return result
