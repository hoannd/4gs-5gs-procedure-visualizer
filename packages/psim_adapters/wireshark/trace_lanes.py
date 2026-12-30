"""Read which frames of a trace need each other, before tshark (C.4.6).

SCTP and UDP are one lane. A range of its frames starts with earlier frames
that its own frames need, and no result is taken from those. TCP is the
other lane. It is divided by connection, because TLS and HPACK have a state
from the first frame of a connection to the last one.
"""

import heapq
from array import array
from bisect import bisect_left
from collections import defaultdict
from collections.abc import Collection, Iterator
from dataclasses import dataclass, field
from itertools import islice
from pathlib import Path
from typing import Final

from psim_adapters.wireshark.frame_copies import FrameCopies
from psim_adapters.wireshark.frame_transports import (
    SCTP,
    TCP,
    FrameTransport,
    find_transport,
    list_data_chunks,
)
from psim_adapters.wireshark.pcapng_reader import (
    INTERFACE_BLOCK,
    read_blocks_and_frames,
)

# Numbers of 4 bytes, enough for a frame number.
NUMBERS: Final = "I"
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
class PartContent:
    """The frame numbers of a part."""

    own: array[int]
    extra: tuple[int, ...] = ()
    has_connections: bool = False


@dataclass(slots=True)
class RangeLane:
    """The frames of SCTP and UDP."""

    sizes: PartSizes
    frames: array[int] = field(default_factory=lambda: array(NUMBERS))
    # The association of each frame with data, or 0. Each direction and each
    # new verification tag counts as another one.
    associations: array[int] = field(default_factory=lambda: array(NUMBERS))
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

    def divide(self) -> Iterator[PartContent]:
        """Return the ranges with the earlier frames that they need."""
        size = max(
            self.sizes.range_frames,
            _divide_up(len(self.frames), self.sizes.parts_max),
        )
        for start in range(0, len(self.frames), size):
            stop = min(start + size, len(self.frames))
            earlier = tuple(sorted(self.list_earlier(start, stop)))
            yield PartContent(self.frames[start:stop], earlier)

    def list_earlier(self, start: int, stop: int) -> set[int]:
        """Return the frames before a range that its own frames need.

        Args:
            start: Index in `frames` of the first frame of the range.
            stop: Index after its last frame.
        """
        first, last = self.frames[start], self.frames[stop - 1]
        earlier = {*self.frames[max(0, start - self.sizes.overlap) : start]}
        for association in {*self.associations[start:stop]}:
            earlier.update(self.setup.get(association, ()))
        position = bisect_left(self.repeated, (first, 0))
        for number, original in islice(self.repeated, position, None):
            if number > last:
                break
            earlier.add(original)
        return {number for number in earlier if number < first}


@dataclass(slots=True)
class ConnectionLane:
    """The frames of TCP, and those whose transport is not clear.

    The second kind can have a connection in a tunnel, so all of these stay
    together.
    """

    sizes: PartSizes
    frames: array[int] = field(default_factory=lambda: array(NUMBERS))
    # The connection of each frame, as an index of `loads`.
    owners: array[int] = field(default_factory=lambda: array(NUMBERS))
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

    def divide(self) -> Iterator[PartContent]:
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
        contents = [array(NUMBERS) for _ in range(count)]
        parts = [contents[places[group]] for group in groups]
        for number, owner in zip(self.frames, self.owners, strict=True):
            parts[owner].append(number)
        for content in contents:
            if content:
                yield PartContent(content, has_connections=True)

    def list_whole(self, wanted: Collection[int]) -> list[int]:
        """Return all frames of the connections that have a wanted frame."""
        groups = self._join_fragments()
        chosen = {
            groups[owner]
            for number, owner in zip(self.frames, self.owners, strict=True)
            if number in wanted
        }
        return [
            number
            for number, owner in zip(self.frames, self.owners, strict=True)
            if groups[owner] in chosen
        ]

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


@dataclass(frozen=True, slots=True)
class TraceLanes:
    """The frames of a trace in their two lanes."""

    ranges: RangeLane
    connections: ConnectionLane
    copies: FrameCopies
    frame_count: int


def read_lanes(trace: Path, sizes: PartSizes) -> TraceLanes:
    """Read the headers of all frames.

    Raises:
        ToolError: The trace is not a complete PCAPNG file.
    """
    ranges, connections = RangeLane(sizes), ConnectionLane(sizes)
    copies = FrameCopies()
    interface_count = 0
    frame_count = 0
    for block, frame in read_blocks_and_frames(trace):
        if frame is None:
            interface_count += block.kind == INTERFACE_BLOCK
            continue
        frame_count += 1
        transport = find_transport(frame.data, frame.link_type)
        if transport is None or transport.protocol == TCP:
            connections.add(frame_count, transport, len(frame.data))
        else:
            ranges.add(frame_count, transport, frame.data)
        # A trace of one capture point has no copies.
        if transport is not None and interface_count > 1:
            copies.add(frame_count, transport, frame)
    return TraceLanes(ranges, connections, copies, frame_count)
