"""Port to the writer of the trace that S3 makes from the merged trace."""

from collections.abc import Iterable
from contextlib import AbstractContextManager
from pathlib import Path
from typing import NamedTuple, Protocol


class FrameChange(NamedTuple):
    """Bytes of one frame that S3 replaces by the same number of bytes."""

    frame: int
    old: bytes
    new: bytes
    # The security context that is the reason for the change.
    context: str
    # A person reads this comment in the derived trace.
    comment: str
    # Place of the signalling message in the frame, when S3 divided it.
    message: int | None = None


class DerivedCapture(NamedTuple):
    """The new file, its ID, and the changes that were not possible."""

    path: Path
    trace_id: str
    # The frame does not have these bytes in one piece.
    missed: tuple[FrameChange, ...]


class ForWritingDerivedTraces(Protocol):
    """Copy a trace and change some of its frames (C.3.5)."""

    def write(
        self, source: Path, changes: Iterable[FrameChange]
    ) -> AbstractContextManager[DerivedCapture]:
        """Write a trace with the same frames, times and lengths.

        A changed frame also gets the comment. The new file exists only
        inside the `with` block.

        Args:
            source: The merged trace.
            changes: In the order of the frames. Two changes of a frame can
                have any order.

        Raises:
            ToolError: The source is damaged, or a change does not fit it.
        """
        ...
