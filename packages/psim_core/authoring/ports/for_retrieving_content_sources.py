"""Port to the files that a Content Author writes."""

from collections.abc import Sequence
from pathlib import PurePosixPath
from typing import Protocol

from psim_core.authoring.source_document import SourceDocument


class ForRetrievingContentSources(Protocol):
    """Read the files of the content directory, without their meaning."""

    def list_paths(self) -> Sequence[PurePosixPath]:
        """Return the path of each content file, in a fixed order."""
        ...

    def retrieve(self, path: PurePosixPath) -> SourceDocument:
        """Return the data of one file, with its line numbers.

        Raises:
            ContentSyntaxError: The file has a syntax fault, or a value that
                JSON does not have.
            NotFoundError: The file does not exist.
        """
        ...
