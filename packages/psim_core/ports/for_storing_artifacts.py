"""Port to the Evidence Store and the publish root."""

from contextlib import AbstractContextManager
from pathlib import Path, PurePosixPath
from typing import Protocol


class ForStoringArtifacts(Protocol):
    """Keep the results of the stages.

    `psim_core.model.artifact_paths` gives the place of each result. A result
    is complete or absent: no reader sees a part of it.
    """

    def store(self, path: PurePosixPath, data: bytes) -> None:
        """Write one file, and replace an old one in one operation."""
        ...

    def store_directory(
        self, path: PurePosixPath
    ) -> AbstractContextManager[Path]:
        """Give an empty directory, and move it to its place at the end.

        The directory disappears when the block raises an exception. When the
        place already has a result, that result stays, because the same
        inputs give the same result.
        """
        ...

    def retrieve(self, path: PurePosixPath) -> bytes:
        """Return the content of one file.

        Raises:
            NotFoundError: The store does not have this file.
        """
        ...

    def retrieve_directory(self, path: PurePosixPath) -> Path:
        """Return a directory. The caller only reads it.

        Raises:
            NotFoundError: The store does not have this directory.
        """
        ...

    def exists(self, path: PurePosixPath) -> bool:
        """Tell whether the store has the file or the directory."""
        ...

    def lock(self, path: PurePosixPath) -> AbstractContextManager[None]:
        """Hold a part of the store for one writer. Another writer waits.

        Readers do not wait. The lock ends with the block, or with the
        program.
        """
        ...

    def remove(self, path: PurePosixPath) -> None:
        """Delete a file or a directory. A missing one is not an error."""
        ...
