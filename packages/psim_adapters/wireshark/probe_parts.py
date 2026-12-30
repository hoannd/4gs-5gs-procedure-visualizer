"""Read the parts of a trace for the stage Probe in several processes.

Each part gives its frames in their order. This module puts them together
again, so S2 sees the same frames as when one tshark reads the whole trace.
"""

import heapq
import marshal
from collections.abc import Iterable, Iterator, Sequence
from contextlib import ExitStack
from dataclasses import dataclass, field, replace
from operator import attrgetter
from pathlib import Path
from typing import BinaryIO, Final

from psim_adapters.wireshark.part_decoding import DecodingProcesses
from psim_adapters.wireshark.pdu_carriers import CONNECTION_FIELD, PORT_FIELDS
from psim_adapters.wireshark.probe_frame_reader import (
    ProbeFrameReader,
    find_endpoints,
    find_layers,
)
from psim_adapters.wireshark.trace_parts import TracePart
from psim_adapters.wireshark.tshark_fields import FieldRow
from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.model.errors import ToolError
from psim_core.model.trace_reports import Transport

_FRAMES_SUFFIX: Final = ".frames"
# Bytes for the length of a frame in the temporary file.
_SIZE_LENGTH: Final = 4


@dataclass(slots=True)
class _Connection:
    """A TCP connection that tshark found in a part."""

    first_frame: int
    ends: frozenset[Endpoint]
    # Whether only ICMP errors have packets of it. No result shows it then.
    is_error: bool


@dataclass(slots=True)
class PartSummary:
    """What a process tells about its part, except for the frames."""

    frame_count: int = 0
    # By the number that tshark gave it in this part.
    connections: dict[int, _Connection] = field(default_factory=dict)
    # The ports of the SCTP associations. tshark knows an association by its
    # ports and tags, and not by its addresses.
    associations: set[frozenset[int]] = field(default_factory=set)
    # A frame has a transport inside another one.
    has_tunnel: bool = False

    def add(self, row: FieldRow) -> None:
        """Read the row of the next frame."""
        self.frame_count += 1
        layers = find_layers(row)
        if layers is None:
            return
        streams = row.get(CONNECTION_FIELD, ())
        if sum(name in row for name in PORT_FIELDS) > 1 or len(streams) > 1:
            self.has_tunnel = True
            return
        ends = find_endpoints(row, layers)
        if ends is None:
            # tshark can still have counted a connection.
            self.has_tunnel |= bool(streams)
        elif streams:
            connection = self.connections.setdefault(
                int(streams[0]),
                _Connection(self.frame_count, frozenset(ends), is_error=True),
            )
            connection.is_error &= layers.is_error
        elif layers.transport is Transport.SCTP and not layers.is_error:
            self.associations.add(frozenset(end.port for end in ends))


def read_parts(
    reader: ProbeFrameReader,
    parts: Sequence[TracePart],
    processes: DecodingProcesses,
) -> Iterator[ProbeFrame] | None:
    """Return the frames of all parts, or None when they do not fit.

    The parts do not fit when a tunnel has a connection that is also in
    another part. No parts do not fit either.

    Raises:
        ToolError: tshark failed, or a process ended too early.
    """
    if not parts:
        return None
    with processes.open_pool(len(parts), _keep_reader, reader) as pool:
        summaries = processes.run(pool, _read_part, [(p,) for p in parts])
    numbers = number_connections(parts, summaries)
    if numbers is None or _shares_association(parts, summaries):
        return None
    return _merge_frames(parts, numbers)


def number_connections(
    parts: Sequence[TracePart], summaries: Sequence[PartSummary]
) -> list[dict[int, int]] | None:
    """Return the numbers of the connections of each part in the whole trace.

    tshark counts the connections by their first frame.

    Returns:
        None when a connection can be in two parts.
    """
    if any(summary.has_tunnel for summary in summaries):
        return None
    starts = sorted(
        (
            (part.numbers[connection.first_frame - 1], old, index, connection)
            for index, (part, summary) in enumerate(
                zip(parts, summaries, strict=True)
            )
            for old, connection in summary.connections.items()
        ),
        key=lambda item: item[:2],
    )
    numbers: list[dict[int, int]] = [{} for _ in parts]
    owners: dict[frozenset[Endpoint], int] = {}
    count = 0
    for _, old, index, connection in starts:
        if owners.setdefault(connection.ends, index) != index:
            if connection.is_error:
                # In the whole trace, the error belongs to the connection
                # that caused it, so tshark does not count a new one.
                continue
            return None
        numbers[index][old] = count
        count += 1
    return numbers


def _shares_association(
    parts: Sequence[TracePart], summaries: Sequence[PartSummary]
) -> bool:
    """Tell whether an SCTP association can be in and outside a tunnel."""
    tunnels: set[frozenset[int]] = set()
    ranges: set[frozenset[int]] = set()
    for part, summary in zip(parts, summaries, strict=True):
        kind = tunnels if part.has_connections else ranges
        kind |= summary.associations
    return not tunnels.isdisjoint(ranges)


def _merge_frames(
    parts: Sequence[TracePart], numbers: Sequence[dict[int, int]]
) -> Iterator[ProbeFrame]:
    with ExitStack() as stack:
        files = [
            stack.enter_context(_get_frames_path(part).open("rb"))
            for part in parts
        ]
        yield from heapq.merge(
            *map(_read_frames, files, numbers, strict=True),
            key=attrgetter("number"),
        )


_readers: list[ProbeFrameReader] = []


def _keep_reader(reader: ProbeFrameReader) -> None:
    # The process gets it once, and not with each part.
    _readers[:] = [reader]


def _read_part(part: TracePart) -> PartSummary:
    (reader,) = _readers
    summary = PartSummary()
    with _get_frames_path(part).open("wb") as file:
        _write_frames(
            file,
            (
                replace(frame, number=number)
                for frame in reader.read(
                    part.path, part.path.parent, summary.add
                )
                if (number := part.find_number(frame.number)) is not None
            ),
        )
    # tshark can end without an error after a part of a damaged file.
    if summary.frame_count != len(part.numbers):
        raise ToolError("tshark did not read each frame of a part")
    # The disk can be small, and other parts still need their files.
    part.path.unlink()
    return summary


def _get_frames_path(part: TracePart) -> Path:
    return part.path.with_suffix(_FRAMES_SUFFIX)


def _write_frames(file: BinaryIO, frames: Iterable[ProbeFrame]) -> None:
    for frame in frames:
        # marshal is faster than JSON. Only this program reads the file, so a
        # change of the format has no effect.
        data = marshal.dumps(
            (
                frame.number,
                frame.ts,
                str(frame.transport),
                tuple(frame.source),
                tuple(frame.destination),
                frame.stream,
                frame.is_opening,
                frame.has_payload,
                frame.is_decoded,
                dict(frame.fields),
                tuple(dict(message) for message in frame.messages),
            )
        )
        file.write(len(data).to_bytes(_SIZE_LENGTH))
        file.write(data)


def _read_frames(
    file: BinaryIO, numbers: dict[int, int]
) -> Iterator[ProbeFrame]:
    while size := file.read(_SIZE_LENGTH):
        data = file.read(int.from_bytes(size))
        # Only a process of this program wrote the file.
        (
            number,
            ts,
            transport,
            source,
            destination,
            stream,
            *rest,
        ) = marshal.loads(data)  # noqa: S302
        yield ProbeFrame(
            number,
            ts,
            Transport(transport),
            Endpoint(*source),
            Endpoint(*destination),
            None if stream is None else numbers[stream],
            *rest,
        )
