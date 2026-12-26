"""Check the content in the four layers of figure D1-3."""

from dataclasses import dataclass
from pathlib import PurePosixPath

from psim_core.authoring.content_issue import ContentIssue, Severity
from psim_core.authoring.content_set import ContentSet, load_content
from psim_core.authoring.meaning_rules import list_meaning_issues
from psim_core.authoring.ports.for_retrieving_content_sources import (
    ForRetrievingContentSources,
)
from psim_core.authoring.reference_rules import list_reference_issues
from psim_core.authoring.stability_rules import list_stability_issues
from psim_core.model.scenario import BuiltVariant, ScenarioIndex
from psim_core.ports.for_retrieving_content import ForRetrievingContent


@dataclass(frozen=True, slots=True)
class ContentReport:
    """Result of a check."""

    content: ContentSet
    issues: tuple[ContentIssue, ...]

    @property
    def has_errors(self) -> bool:
        """Tell whether a build is not possible."""
        return any(issue.severity is Severity.ERROR for issue in self.issues)


class ValidateContentUseCase:
    """Find the faults of the content before a person sees a diagram."""

    def __init__(
        self,
        sources: ForRetrievingContentSources,
        builds: ForRetrievingContent,
    ) -> None:
        """Take the files of the author and the earlier builds."""
        self._sources = sources
        self._builds = builds

    def execute(self, previous_rev: str | None = None) -> ContentReport:
        """Return all findings of the first layer that has an error.

        A layer needs the layers before it, so the check stops there.

        Args:
            previous_rev: Build whose step IDs must keep their meaning.

        Raises:
            NotFoundError: The previous build does not exist.
        """
        previous = self._retrieve_variants(previous_rev)
        content, issues = load_content(self._sources)
        report = ContentReport(content, tuple(issues))
        for check in (
            list_reference_issues,
            list_meaning_issues,
            lambda content: list_stability_issues(content, previous),
        ):
            if report.has_errors:
                break
            report = ContentReport(content, (*report.issues, *check(content)))
        return report

    def _retrieve_variants(
        self, content_rev: str | None
    ) -> dict[str, BuiltVariant]:
        if content_rev is None:
            return {}
        root = PurePosixPath("scenario")
        index = ScenarioIndex.from_json(
            self._builds.retrieve(content_rev, root / "index.json")
        )
        return {
            item.variant: BuiltVariant.from_json(
                self._builds.retrieve(content_rev, root / item.path)
            )
            for item in index.variants
        }
