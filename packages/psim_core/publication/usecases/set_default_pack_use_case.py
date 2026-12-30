"""Choose the pack that a variant shows first (SAD C.8.6)."""

from psim_core.model.errors import NotFoundError
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.publication.evidence_index import set_default
from psim_core.publication.publication_pointers import (
    PUBLISH_ROOT,
    PublicationPointers,
)


class SetDefaultPackUseCase:
    """Change the default pack of a variant."""

    def __init__(self, artifacts: ForStoringArtifacts) -> None:
        """Take the store with the publish root."""
        self._artifacts = artifacts
        self._pointers = PublicationPointers(artifacts)

    def execute(self, pack_id: str) -> StageResult:
        """Make a published pack the default of its variant.

        Raises:
            NotFoundError: The pack is not published.
            InputDataError: A newer pack has replaced this one.
        """
        with self._artifacts.lock(PUBLISH_ROOT):
            index = self._pointers.read_index()
            current = self._pointers.read_current()
            if index is None or current is None:
                raise NotFoundError(f"{pack_id} is not published")
            is_changed = self._pointers.move(
                set_default(index, pack_id), current.content_rev
            )
        return StageResult(pack_id, was_cached=not is_changed)
