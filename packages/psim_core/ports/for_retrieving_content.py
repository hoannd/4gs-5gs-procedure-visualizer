"""Port to the content that the build step made."""

from pathlib import PurePosixPath
from typing import Protocol


class ForRetrievingContent(Protocol):
    """Read the built scenarios, signatures and specs of one revision."""

    def retrieve(self, content_rev: str, path: PurePosixPath) -> bytes:
        """Return one file of a build.

        Raises:
            NotFoundError: The build or the file does not exist.
        """
        ...

    def exists(self, content_rev: str) -> bool:
        """Tell whether the build exists."""
        ...
