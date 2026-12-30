"""Cut a large trace for the Detail pass (SAD C.4.6, ADR-PSIM-039).

sharkd keeps a state for each frame that it loads. The details of a few
messages need only a few of these frames.
"""

from array import array
from bisect import bisect_left, bisect_right
from collections.abc import Collection, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.wireshark.pcapng_writer import copy_frames
from psim_adapters.wireshark.trace_lanes import (
    NUMBERS,
    PartSizes,
    RangeLane,
    read_lanes,
)
from psim_core.model.message_record import MessageRecord, Transport

_CUT_FRAMES_MIN: Final = 1_000_000


@dataclass(frozen=True, slots=True)
class LoadableTrace:
    """A file for sharkd, and the frames that it has."""

    path: Path
    # The number in the trace of each frame of the file. A file with all
    # frames has none.
    numbers: Sequence[int] | None = None


class TraceCutter:
    """Give sharkd a small file in place of a large trace."""

    def __init__(
        self,
        area: TemporaryArea,
        frames_min: int = _CUT_FRAMES_MIN,
        sizes: PartSizes = PartSizes(),  # noqa: B008 - it cannot change
    ) -> None:
        """Take a place for the file, and the size of a large trace."""
        self._area = area
        self._frames_min = frames_min
        self._sizes = sizes

    @contextmanager
    def open(
        self, trace: Path, frame_count: int, records: Collection[MessageRecord]
    ) -> Iterator[LoadableTrace]:
        """Give a file that has all that the messages need.

        Raises:
            ToolError: The trace is not a complete PCAPNG file.
            TemporaryError: The disk is full.
        """
        numbers = (
            self._find_frames(trace, records)
            if frame_count >= self._frames_min
            else None
        )
        if numbers is None:
            yield LoadableTrace(trace)
            return
        with self._area.open_directory() as directory:
            path = directory / "cut.pcapng"
            copy_frames(trace, path, numbers)
            yield LoadableTrace(path, numbers)

    def _find_frames(
        self, trace: Path, records: Collection[MessageRecord]
    ) -> array[int] | None:
        """Return the frames to load, or None for all."""
        lanes = read_lanes(trace, self._sizes)
        wanted = {record.frame for record in records}
        wanted |= {record.body_frame for record in records if record.body_frame}
        in_ranges = {n for n in wanted if _has_number(lanes.ranges.frames, n)}
        if any(
            record.transport is Transport.TCP and record.frame in in_ranges
            for record in records
        ):
            # A connection in a tunnel over UDP. Its start can be anywhere.
            return None
        chosen = set(lanes.connections.list_whole(wanted - in_ranges))
        if in_ranges:
            chosen |= self._list_range(lanes.ranges, in_ranges)
        return array(NUMBERS, sorted(chosen))

    def _list_range(self, lane: RangeLane, wanted: Collection[int]) -> set[int]:
        start = bisect_left(lane.frames, min(wanted))
        stop = bisect_right(lane.frames, max(wanted))
        # A request can show the frame of its answer, which comes later.
        stop = min(stop + self._sizes.overlap, len(lane.frames))
        return lane.list_earlier(start, stop) | {*lane.frames[start:stop]}


def _has_number(numbers: Sequence[int], number: int) -> bool:
    position = bisect_left(numbers, number)
    return position < len(numbers) and numbers[position] == number
