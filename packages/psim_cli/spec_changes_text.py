"""Write the changes of the Message Spec Catalog as Markdown."""

from collections.abc import Iterable, Iterator
from itertools import groupby

from psim_core.authoring.usecases.compare_specs_use_case import SpecChanges
from psim_core.model.spec_generation import DifferenceKind, SpecDifference


def describe_changes(changes: SpecChanges) -> Iterator[str]:
    """Return the lines of the report."""
    yield "# Changes of the Message Spec Catalog"
    yield ""
    yield (
        f"{changes.total} entries, {len(changes.reviewed)} reviewed, "
        f"{len(changes.added)} added, {len(changes.removed)} removed, "
        f"{len(changes.differences)} changes of IEs."
    )
    yield from _list_items(
        "Versions",
        (f"{d}: {old} to {new}" for d, (old, new) in changes.versions.items()),
    )
    yield from _list_items("Added entries", changes.added)
    yield from _list_items("Removed entries", changes.removed)
    for key, group in groupby(changes.differences, lambda d: d.spec_key):
        yield from _list_items(key, map(_describe_difference, group))
    yield from _list_items(
        "Exceptions of presence",
        (
            f"`{key}`: {len(item.ies)} IEs have presence {item.presence}. "
            f"{item.reason} ({', '.join(item.ies)})"
            for key, items in changes.exceptions.items()
            for item in items
        ),
    )


def _list_items(title: str, items: Iterable[str]) -> Iterator[str]:
    lines = [f"- {item}" for item in items]
    if lines:
        yield from ("", f"## {title}", "", *lines)


def _describe_difference(item: SpecDifference) -> str:
    if item.kind in {DifferenceKind.ADDED, DifferenceKind.REMOVED}:
        return f"`{item.ie}`: {item.kind}"
    old, new = item.reference or "none", item.spec or "none"
    return f"`{item.ie}`: {item.kind} {old} to {new}"
