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


class PacketMark(NamedTuple):
    """What makes a packet the same packet at two capture points.

    The identity has the addresses, the number of the IP packet and the
    numbers of the transport protocol, not the bytes of layer 2.
    """

    ts_ns: int
    identity: bytes


class ForMergingCaptures(Protocol):
    """Prepare the uploaded files of one capture session (C.2.2)."""

    def count_packets(self, file: Path) -> int:
        """Read an uploaded file to its end and return its packets.

        Raises:
            InputDataError: The file is not a capture file, or it is damaged.
        """
        ...

    def read_marks(
        self, file: Path, message_fields: Sequence[str]
    ) -> Iterator[PacketMark]:
        """Return a mark for each packet that has a sequence number.

        Raises:
            ToolError: A program failed, or it does not know a field.
        """
        ...

    def merge(
        self,
        files: Sequence[Path],
        clock_offsets_ns: Sequence[int],
        drop_filter: str,
    ) -> AbstractContextManager[MergedCapture]:
        """Correct the clocks, drop packets and merge in this order.

        Each file has an offset: how far its clock is ahead. The method
        takes this value from the time of each packet.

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
