"""Port to the file that a person takes to a computer without a network."""

from collections.abc import Iterable
from pathlib import PurePosixPath
from typing import Protocol


class ForWritingPortableCopies(Protocol):
    """Write the web application and its data into one file."""

    def write(self, files: Iterable[tuple[PurePosixPath, bytes]]) -> None:
        """Add these files to the application, and close the copy.

        The copy is complete or absent, also when `files` raises an
        exception.

        Args:
            files: Path in the site, and content. It takes the place of a
                file of the application with the same path.

        Raises:
            ConflictError: The place of the copy already has a file.
            InputDataError: The application is absent or of another build.
        """
        ...
