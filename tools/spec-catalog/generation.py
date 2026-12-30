"""What each generator gives, and the comparison with a second source."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Self

from psim_core.authoring.entry_comparison import compare_ies
from psim_core.model.spec_entry import SpecEntry, SpecIE
from psim_core.model.spec_generation import DifferenceKind, SpecDifference


@dataclass(frozen=True, slots=True)
class Generation:
    """Entries, and where they differ from the second source."""

    entries: tuple[SpecEntry, ...]
    differences: tuple[SpecDifference, ...] = ()

    @classmethod
    def join(cls, parts: Iterable[Self]) -> Self:
        """Return the entries and the differences of all parts."""
        items = list(parts)
        return cls(
            tuple(entry for item in items for entry in item.entries),
            tuple(item for part in items for item in part.differences),
        )


def compare_entries(
    entry: SpecEntry, reference: tuple[SpecIE, ...] | None
) -> list[SpecDifference]:
    """Return the differences between an entry and the second source.

    `reference` is None if the second source does not have the message. The
    parts of an IE that only one side has are not in the list.
    """
    if reference is None:
        kind = DifferenceKind.ADDED
        return [SpecDifference(spec_key=entry.spec_key, ie="", kind=kind)]
    return list(compare_ies(entry.spec_key, entry.ies, reference))
