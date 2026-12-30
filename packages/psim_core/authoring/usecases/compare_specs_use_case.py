"""Compare the Message Spec Catalog with an earlier one (D.5.6, step 6)."""

from collections.abc import Mapping
from dataclasses import dataclass

from psim_core.authoring.content_issue import Severity
from psim_core.authoring.content_set import ContentSet, load_content
from psim_core.authoring.entry_comparison import compare_ies
from psim_core.authoring.ports.for_retrieving_content_sources import (
    ForRetrievingContentSources,
)
from psim_core.model.errors import InputDataError
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_generation import SpecDifference
from psim_core.model.spec_override import PresenceException, SpecOverride


@dataclass(frozen=True, slots=True)
class SpecChanges:
    """What a reviewer has to read. All names are in a fixed order."""

    added: tuple[str, ...]
    removed: tuple[str, ...]
    # The earlier and the present version of each document that changed.
    versions: Mapping[str, tuple[str, str]]
    # In each difference, `reference` is the earlier value.
    differences: tuple[SpecDifference, ...]
    exceptions: Mapping[str, tuple[PresenceException, ...]]
    reviewed: tuple[str, ...]
    total: int


class CompareSpecsUseCase:
    """Say how the entries changed, after the overrides of both sides."""

    def __init__(
        self,
        base: ForRetrievingContentSources,
        current: ForRetrievingContentSources,
    ) -> None:
        """Take the earlier content and the present content."""
        self._base = base
        self._current = current

    def execute(self) -> SpecChanges:
        """Return the changes.

        Raises:
            InputDataError: A file of one side is not valid.
        """
        old = _load(self._base).map_spec_entries()
        content = _load(self._current)
        new = content.map_spec_entries()
        overrides = sorted(
            (file.model for file in content.list_files(SpecOverride)),
            key=lambda item: item.spec_key,
        )
        return SpecChanges(
            added=tuple(sorted(new.keys() - old.keys())),
            removed=tuple(sorted(old.keys() - new.keys())),
            versions=_compare_versions(old, new),
            differences=tuple(
                difference
                for key in sorted(old.keys() & new.keys())
                for difference in compare_ies(key, new[key].ies, old[key].ies)
            ),
            exceptions={
                item.spec_key: item.exceptions
                for item in overrides
                if item.exceptions
            },
            reviewed=tuple(
                key for key in sorted(new) if new[key].generated.reviewed
            ),
            total=len(new),
        )


def _load(sources: ForRetrievingContentSources) -> ContentSet:
    content, issues = load_content(sources)
    errors = [str(i) for i in issues if i.severity is Severity.ERROR]
    if errors:
        raise InputDataError("\n".join(errors))
    return content


def _compare_versions(
    old: Mapping[str, SpecEntry], new: Mapping[str, SpecEntry]
) -> dict[str, tuple[str, str]]:
    before, after = (
        {entry.source.doc: entry.source.version for entry in entries.values()}
        for entries in (old, new)
    )
    return {
        doc: (before[doc], after[doc])
        for doc in sorted(before.keys() & after.keys())
        if before[doc] != after[doc]
    }
