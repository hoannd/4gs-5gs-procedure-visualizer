"""Divide a trace into parts that tshark can read at the same time (C.4.6).

The parts depend only on the trace. So the Message Index is the same with
any number of processes.

SCTP and UDP are divided into ranges of frames. A range starts with earlier
frames that its own frames need, and no result is taken from those. TCP is
divided by connection, because TLS and HPACK have a state from the first
frame of a connection to the last one.
"""

import heapq
from array import array
from collections import defaultdict
from collections.abc import Iterator
from contextlib import ExitStack
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

from psim_adapters.wireshark.frame_transports import (
    SCTP,
    TCP,
    FrameTransport,
    find_transport,
    list_data_chunks,
)
from psim_adapters.wireshark.pcapng_reader import read_blocks_and_frames
from psim_adapters.wireshark.pcapng_writer import write_block

# Numbers of 4 bytes, enough for a frame number.
_NUMBERS: Final = "I"
# The search for a chunk that was sent before goes back at least this far.
_KNOWN_CHUNKS: Final = 200_000


@dataclass(frozen=True, slots=True)
class PartSizes:
    """When a trace is divided, and into how large parts."""

    # A smaller trace is read whole, because each tshark needs time to start.
    undivided_frames: int = 50_000
    range_frames: int = 50_000
    connection_bytes: int = 32 * 10**6
    # The parts of each lane. In a larger trace, the parts get larger.
    parts_max: int = 100
    # Earlier frames in each range, for the fragments of a message.
    overlap: int = 1_000
    # Frames with data at the start of an SCTP association. They tell the
    # dissector the kind of the radio node.
    setup_frames: int = 10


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
    ranges, connections = _RangeLane(sizes), _ConnectionLane(sizes)
    frame_count = 0
    for _, frame in read_blocks_and_frames(trace):
        if frame is None:
            continue
        frame_count += 1
        transport = find_transport(frame.data, frame.link_type)
        if transport is None or transport.protocol == TCP:
            connections.add(frame_count, transport, len(frame.data))
        else:
            ranges.add(frame_count, transport, frame.data)
    if frame_count <= sizes.undivided_frames:
        return ()
    contents = [*connections.divide(), *ranges.divide()]
    parts = tuple(
        TracePart(
            directory / f"part-{index:03}.pcapng",
            array(_NUMBERS, (*content.extra, *content.own)),
            len(content.extra),
            content.has_connections,
        )
        for index, content in enumerate(contents)
    )
    _write_parts(trace, parts, frame_count)
    return parts


@dataclass(frozen=True, slots=True)
class _PartContent:
    """The frame numbers of a part."""

    own: array[int]
    extra: tuple[int, ...] = ()
    has_connections: bool = False


@dataclass(slots=True)
class _RangeLane:
    """The frames of SCTP and UDP."""

    sizes: PartSizes
    frames: array[int] = field(default_factory=lambda: array(_NUMBERS))
    # The association of each frame with data, or 0. Each direction and each
    # new verification tag counts as another one.
    associations: array[int] = field(default_factory=lambda: array(_NUMBERS))
    # The first frames of each association.
    setup: defaultdict[int, list[int]] = field(
        default_factory=lambda: defaultdict(list)
    )
    # A frame with a chunk that was sent before, and the first frame with it.
    # The dissector reads the payload only the first time.
    repeated: list[tuple[int, int]] = field(default_factory=list)
    _known: dict[bytes, int] = field(default_factory=dict)
    _chunks: dict[bytes, int] = field(default_factory=dict)
    _older_chunks: dict[bytes, int] = field(default_factory=dict)

    def add(self, number: int, transport: FrameTransport, data: bytes) -> None:
        """Add the next frame."""
        self.frames.append(number)
        self.associations.append(0)
        if transport.protocol != SCTP:
            return
        chunk = None
        for chunk in list_data_chunks(data, transport):
            first = self._chunks.get(chunk) or self._older_chunks.get(chunk)
            if first is None:
                self._chunks[chunk] = number
            elif first != number:
                self.repeated.append((number, first))
        if chunk is None:
            return
        # Without the TSN, the key names the association.
        association = self._known.setdefault(
            transport.hosts + chunk[:8], len(self._known) + 1
        )
        self.associations[-1] = association
        if len(self.setup[association]) < self.sizes.setup_frames:
            self.setup[association].append(number)
        if len(self._chunks) >= _KNOWN_CHUNKS:
            self._older_chunks, self._chunks = self._chunks, {}

    def divide(self) -> Iterator[_PartContent]:
        """Return the ranges with the earlier frames that they need."""
        size = max(
            self.sizes.range_frames,
            _divide_up(len(self.frames), self.sizes.parts_max),
        )
        repeated = iter([*self.repeated, (1 << 32, 0)])
        frame, first = next(repeated)
        for start in range(0, len(self.frames), size):
            own = self.frames[start : start + size]
            needed = {*self.frames[max(0, start - self.sizes.overlap) : start]}
            for association in {*self.associations[start : start + size]}:
                needed.update(
                    number
                    for number in self.setup.get(association, ())
                    if number < own[0]
                )
            while frame <= own[-1]:
                if first < own[0]:
                    needed.add(first)
                frame, first = next(repeated)
            yield _PartContent(own, tuple(sorted(needed)))


@dataclass(slots=True)
class _ConnectionLane:
    """The frames of TCP, and those whose transport is not clear.

    The second kind can have a connection in a tunnel, so all of these stay
    together.
    """

    sizes: PartSizes
    frames: array[int] = field(default_factory=lambda: array(_NUMBERS))
    # The connection of each frame, as an index of `loads`.
    owners: array[int] = field(default_factory=lambda: array(_NUMBERS))
    # The bytes of each connection.
    loads: list[int] = field(default_factory=list)
    _known: dict[tuple[bytes, bytes | None], int] = field(default_factory=dict)

    def add(
        self, number: int, transport: FrameTransport | None, length: int
    ) -> None:
        """Add the next frame."""
        key = (b"", None) if transport is None else transport[1:3]
        owner = self._known.setdefault(key, len(self.loads))
        if owner == len(self.loads):
            self.loads.append(0)
        self.loads[owner] += length
        self.frames.append(number)
        self.owners.append(owner)

    def divide(self) -> Iterator[_PartContent]:
        """Return parts of about equal size with whole connections."""
        groups = self._join_fragments()
        loads: defaultdict[int, int] = defaultdict(int)
        for owner, load in enumerate(self.loads):
            loads[groups[owner]] += load
        count = min(
            _divide_up(sum(self.loads), self.sizes.connection_bytes),
            self.sizes.parts_max,
        )
        # The largest group goes first, always to the smallest part.
        heap = [(0, part) for part in range(count)]
        places = {}
        for group in sorted(loads, key=lambda item: (-loads[item], item)):
            load, part = heapq.heappop(heap)
            places[group] = part
            heapq.heappush(heap, (load + loads[group], part))
        contents = [array(_NUMBERS) for _ in range(count)]
        parts = [contents[places[group]] for group in groups]
        for number, owner in zip(self.frames, self.owners, strict=True):
            parts[owner].append(number)
        for content in contents:
            if content:
                yield _PartContent(content, has_connections=True)

    def _join_fragments(self) -> list[int]:
        """Return the group of each connection.

        An IP fragment has no ports. When two hosts have one, all their
        connections make one group.
        """
        fragments = {
            hosts: owner
            for (hosts, ports), owner in self._known.items()
            if ports is None
        }
        return [
            fragments.get(hosts, owner)
            for (hosts, _), owner in self._known.items()
        ]


def _divide_up(value: int, divisor: int) -> int:
    return -(-value // divisor)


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
