"""The two files of the publish root that change (SAD B.7.4)."""

from pathlib import PurePosixPath
from typing import Final

from psim_core.model import EvidenceIndex
from psim_core.model.artifact_paths import (
    CURRENT_FILE_PATH,
    EVIDENCE_INDEX_PATH,
)
from psim_core.model.publication import (
    MIN_APP_VERSION,
    CurrentPublication,
)
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts

# One program at a time changes the publish root. Without this, two of them
# read the same index, and the change of the first one is lost.
PUBLISH_ROOT: Final = PurePosixPath("publish")


class PublicationPointers:
    """Read and move `evidence/index.json` and `current.json`.

    The caller holds the lock of `PUBLISH_ROOT` from the read to the move.
    """

    def __init__(self, artifacts: ForStoringArtifacts) -> None:
        """Take the store with the publish root."""
        self._artifacts = artifacts

    def read_index(self) -> EvidenceIndex | None:
        """Return the index, or None before the first publication."""
        if not self._artifacts.exists(EVIDENCE_INDEX_PATH):
            return None
        return EvidenceIndex.from_json(
            self._artifacts.retrieve(EVIDENCE_INDEX_PATH)
        )

    def read_current(self) -> CurrentPublication | None:
        """Return the pointer, or None before the first publication."""
        if not self._artifacts.exists(CURRENT_FILE_PATH):
            return None
        return CurrentPublication.from_json(
            self._artifacts.retrieve(CURRENT_FILE_PATH)
        )

    def shows(self, index: EvidenceIndex, content_rev: str) -> bool:
        """Tell whether the readers see this index and this content."""
        return (
            self.read_index() == index
            and self.read_current() == _build_current(index, content_rev)
        )

    def move(self, index: EvidenceIndex, content_rev: str) -> bool:
        """Show this index and this content, `current.json` last.

        Returns:
            False when the readers see both already.
        """
        if self.shows(index, content_rev):
            return False
        if self.read_index() != index:
            self._artifacts.store(EVIDENCE_INDEX_PATH, index.to_json())
        self._artifacts.store(
            CURRENT_FILE_PATH, _build_current(index, content_rev).to_json()
        )
        return True


def _build_current(
    index: EvidenceIndex, content_rev: str
) -> CurrentPublication:
    return CurrentPublication(
        schema_version=1,
        content_rev=content_rev,
        evidence_version=index.version,
        min_app_version=MIN_APP_VERSION,
    )
