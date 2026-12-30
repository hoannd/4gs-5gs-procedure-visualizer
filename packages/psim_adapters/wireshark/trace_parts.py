"""Divide a trace into parts that tshark can read at the same time (C.4.6).

The parts depend only on the trace. So the Message Index is the same with
any number of processes.
"""

from array import array
from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path

from psim_adapters.wireshark.pcapng_reader import read_blocks_and_frames
from psim_adapters.wireshark.pcapng_writer import write_block
from psim_adapters.wireshark.trace_lanes import NUMBERS, PartSizes, read_lanes


@dataclass(frozen=True, slots=True)
class TracePart:
    """One file with some frames of the trace, in their order."""

    path: Path
    # The number in the trace of each frame of the file.
    numbers: array[int]
    # So many frames at the start belong to another part.
    extra_count: int
    has_connections: bool

    def find_number(self, number: int) -> int | None:
        """Return the number in the trace, or None for an extra frame."""
        if number <= self.extra_count:
            return None
        return self.numbers[number - 1]


def split_trace(
    trace: Path, directory: Path, sizes: PartSizes
) -> tuple[TracePart, ...]:
    """Write the parts of a trace. A small trace has none.

    Args:
        trace: A PCAPNG file.
        directory: An empty directory for the files.
        sizes: When and how to divide.

    Raises:
        ToolError: The trace is not a complete PCAPNG file.
    """
    lanes = read_lanes(trace, sizes)
    frame_count = lanes.frame_count
    if frame_count <= sizes.undivided_frames:
        return ()
    contents = [*lanes.connections.divide(), *lanes.ranges.divide()]
    parts = tuple(
        TracePart(
            directory / f"part-{index:03}.pcapng",
            array(NUMBERS, (*content.extra, *content.own)),
            len(content.extra),
            content.has_connections,
        )
        for index, content in enumerate(contents)
    )
    _write_parts(trace, parts, frame_count)
    return parts


def _write_parts(
    trace: Path, parts: tuple[TracePart, ...], frame_count: int
) -> None:
    """Copy each frame to its parts, and all other blocks to each part.

    The other blocks have the interfaces, and they can have keys.
    """
    owners = array("H", bytes(2 * (frame_count + 1)))
    extras: defaultdict[int, list[int]] = defaultdict(list)
    for index, part in enumerate(parts):
        for number in part.numbers[: part.extra_count]:
            extras[number].append(index)
        for number in part.numbers[part.extra_count :]:
            owners[number] = index
    with ExitStack() as stack:
        files = [stack.enter_context(part.path.open("wb")) for part in parts]
        number = 0
        for block, frame in read_blocks_and_frames(trace):
            if frame is None:
                for file in files:
                    write_block(file, block)
                continue
            number += 1
            write_block(files[owners[number]], block)
            for index in extras.get(number, ()):
                write_block(files[index], block)
