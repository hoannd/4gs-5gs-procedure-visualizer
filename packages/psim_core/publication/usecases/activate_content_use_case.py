"""Show another build of the content (SAD B.7.4 and G.2.1)."""

from pathlib import PurePosixPath
from typing import Final

from psim_core.model.errors import InputDataError
from psim_core.model.publication import check_committed
from psim_core.model.scenario import BuiltVariant, ScenarioIndex
from psim_core.model.spec_entry import SpecEntry, SpecIndex
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.publication.evidence_index import add_variants
from psim_core.publication.publication_pointers import (
    PUBLISH_ROOT,
    PublicationPointers,
)

_SCENARIO: Final = PurePosixPath("scenario")
_SPEC: Final = PurePosixPath("spec")
_INDEX_FILE: Final = "index.json"


class ActivateContentUseCase:
    """Point `current.json` to a build that is in the publish root.

    The packs stay. An older build can be active again in the same way.
    """

    def __init__(
        self, content: ForRetrievingContent, artifacts: ForStoringArtifacts
    ) -> None:
        """Take the builds and the store with the publish root."""
        self._content = content
        self._artifacts = artifacts
        self._pointers = PublicationPointers(artifacts)

    def execute(self, content_rev: str) -> StageResult:
        """Check all files of the build, and then move the pointers.

        Raises:
            NotFoundError: The build or one of its files does not exist.
            InputDataError: The build has no commit, or a file is damaged or
                from another build.
        """
        check_committed(content_rev)
        scenarios = self._check_build(content_rev)
        with self._artifacts.lock(PUBLISH_ROOT):
            index = add_variants(
                self._pointers.read_index(),
                (item.variant for item in scenarios.variants),
            )
            is_changed = self._pointers.move(index, content_rev)
        return StageResult(content_rev, was_cached=not is_changed)

    def _check_build(self, content_rev: str) -> ScenarioIndex:
        # A copy to the server can stop in the middle.
        scenarios = ScenarioIndex.from_json(
            self._content.retrieve(content_rev, _SCENARIO / _INDEX_FILE)
        )
        specs = SpecIndex.from_json(
            self._content.retrieve(content_rev, _SPEC / _INDEX_FILE)
        )
        variants = [
            BuiltVariant.from_json(
                self._content.retrieve(content_rev, _SCENARIO / item.path)
            )
            for item in scenarios.variants
        ]
        for entry in specs.entries:
            SpecEntry.from_json(
                self._content.retrieve(content_rev, _SPEC / entry.path)
            )
        found = {scenarios.content_rev, specs.content_rev}
        found.update(item.content_rev for item in variants)
        if others := found - {content_rev}:
            raise InputDataError(
                f"the build {content_rev} has files of "
                f"{', '.join(sorted(others))}"
            )
        return scenarios
