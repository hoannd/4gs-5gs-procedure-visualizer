"""Port to the programs that read and merge capture files."""

from collections.abc import Iterator, Sequence
from contextlib import AbstractContextManager
from pathlib import Path
from typing import NamedTuple, Protocol

from psim_core.model.identifiers import CapturedFrame


class MergedCapture(NamedTuple):
    """The merged file, and how many interfaces each input file gave it.

    The interfaces have the order of the input files.
    """

    path: Path
    interface_counts: tuple[int, ...]


class ForMergingCaptures(Protocol):
    """Prepare the uploaded files of one capture session (C.2.2)."""

    def count_packets(self, file: Path) -> int:
        """Read an uploaded file to its end and return its packets.

        Raises:
            InputDataError: The file is not a capture file, or it is damaged.
        """
        ...

    def merge(
        self, files: Sequence[Path], drop_filter: str
    ) -> AbstractContextManager[MergedCapture]:
        """Drop packets from each file and merge the files in this order.

        The merged file exists only inside the `with` block. The same files
        give the same bytes when the same programs run on the same machine.

        Raises:
            InputDataError: A file holds keys. Keys must not be in the vault.
            ToolError: A program failed.
        """
        ...

    def read_frames(self, merged: Path) -> Iterator[CapturedFrame]:
        """Return the frames of the merged file in their order.

        Raises:
            ToolError: The file is not one that `merge` made.
        """
        ...
