#!/usr/bin/env python3
"""Build a large trace from copies of the lab traces, for the measurements.

The same lab traces and the same size always give the same bytes. The file is
not for Git (IMP-PSIM-001, section 5.3, table 33).
"""

import argparse
import hashlib
import heapq
import json
import struct
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Final, NamedTuple

from identifier_forms import (
    LengthChangeError,
    Place,
    apply_mask,
    find_places,
    make_mask,
)
from ip_frames import FrameError, check_frame, rewrite_frame
from lab_sources import MAX_SESSIONS, SITE_COUNT, SOURCES, Rule, Source
from psim_adapters.wireshark.pcapng_reader import read_frames
from psim_core.model.errors import PsimError
from psim_core.model.identifiers import CapturedFrame

TOOL_NAME: Final = "build_large_trace.py"

_NANOSECONDS: Final = 10**9
# 2026-01-01T00:00:00Z. The lab traces are from the end of that year.
START_NS: Final = 1_767_225_600 * _NANOSECONDS
# Longer than each source, so the sessions of a site do not overlap.
SESSION_PERIOD_NS: Final = 140 * _NANOSECONDS

_ETHERNET: Final = 1
_SNAPSHOT_LENGTH: Final = 262_144
_PACKET_BLOCK_OVERHEAD: Final = 32
_WRITE_BYTES: Final = 1 << 20
_MEGABYTE: Final = 10**6


class LargeTraceError(PsimError):
    """The large trace cannot be built from these inputs."""


class TimedBlock(NamedTuple):
    """A packet block with its place in the file."""

    # The time, or that of an earlier frame of the session when it is later:
    # a capture can have two frames in the wrong order, and a copy keeps it.
    order_ns: int
    lane: int
    number: int
    ts_ns: int
    block: bytes
    origin: FrameOrigin


class FrameOrigin(NamedTuple):
    """The frame of a lab trace that a frame of the large trace copies."""

    source: str
    session: int
    # From 1, as in Wireshark.
    frame: int


# From the index of a frame to its places, each with the index of its rule.
type _Places = dict[int, list[tuple[int, Place]]]


class _LabTrace(NamedTuple):
    source: Source
    frames: list[CapturedFrame]
    address_places: _Places
    subscriber_places: _Places


class TraceSummary(NamedTuple):
    """What the build wrote."""

    sha256: str
    byte_count: int
    frame_count: int
    sessions_per_source: int
    first_ts_ns: int
    last_ts_ns: int


def write_large_trace(
    golden: Path,
    output: Path,
    size_bytes: int,
    origins: list[FrameOrigin] | None = None,
) -> TraceSummary:
    """Write whole sessions until the file has `size_bytes` or more.

    Args:
        golden: The directory `test/golden`.
        output: The file to write.
        size_bytes: The least size of the file.
        origins: Gets the origin of each frame, in the order of the file.

    Raises:
        LargeTraceError: A lab trace is not as expected, or the size needs
            more sessions than there are subscribers.
        ToolError: A lab trace is not a complete PCAPNG file.
    """
    traces = [_read_trace(golden, source) for source in SOURCES]
    header = _make_file_header()
    # A copy has the length of its source.
    pair_bytes = sum(
        len(_make_packet_block(frame.ts_ns, frame.data))
        for trace in traces
        for frame in trace.frames
    )
    sessions = max(1, -(-(size_bytes - len(header)) // pair_bytes))
    if sessions > MAX_SESSIONS:
        raise LargeTraceError(
            f"{size_bytes} bytes need {sessions} sessions of each source, "
            f"the limit is {MAX_SESSIONS}"
        )

    lanes = [
        _copy_frames(trace, site, site * len(traces) + index, sessions)
        for site in range(SITE_COUNT)
        for index, trace in enumerate(traces)
    ]
    digest = hashlib.sha256()
    buffer = bytearray(header)
    byte_count = frame_count = first_ts_ns = last_ts_ns = 0
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as file:
        for item in heapq.merge(*lanes):
            first_ts_ns = first_ts_ns or item.order_ns
            last_ts_ns = item.order_ns
            frame_count += 1
            if origins is not None:
                origins.append(item.origin)
            buffer += item.block
            if len(buffer) >= _WRITE_BYTES:
                digest.update(buffer)
                byte_count += file.write(buffer)
                buffer.clear()
        digest.update(buffer)
        byte_count += file.write(buffer)
    return TraceSummary(
        digest.hexdigest(),
        byte_count,
        frame_count,
        sessions,
        first_ts_ns,
        last_ts_ns,
    )


def _read_trace(golden: Path, source: Source) -> _LabTrace:
    path = golden / source.path
    frames = list(read_frames(path))
    if not frames:
        raise LargeTraceError(f"{path} has no frames")
    for number, frame in enumerate(frames, start=1):
        if frame.link_type != _ETHERNET or frame.original_length != len(
            frame.data
        ):
            raise LargeTraceError(f"{path}: frame {number} is not complete")
        try:
            check_frame(frame.data)
        except FrameError as err:
            raise LargeTraceError(f"{path}: frame {number}: {err}") from err
    times = [frame.ts_ns for frame in frames]
    if max(times) - min(times) >= SESSION_PERIOD_NS:
        raise LargeTraceError(f"{path} is longer than one session")
    # The old values of the rules are the same for each site and session.
    return _LabTrace(
        source,
        frames,
        _find_all(frames, source.list_address_rules(0)),
        _find_all(frames, source.list_subscriber_rules(0)),
    )


def _copy_frames(
    trace: _LabTrace, site: int, lane: int, session_count: int
) -> Iterator[TimedBlock]:
    """Return the frames of all sessions of one source on one site."""
    source, frames = trace.source, trace.frames
    local = _change_all(
        [frame.data for frame in frames],
        trace.address_places,
        source.list_address_rules(site),
    )
    lane_count = SITE_COUNT * len(SOURCES)
    lane_start_ns = START_NS + lane * SESSION_PERIOD_NS // lane_count
    lab_start_ns = min(frame.ts_ns for frame in frames)
    for session in range(site, session_count, SITE_COUNT):
        turn = session // SITE_COUNT
        shift_ns = lane_start_ns + turn * SESSION_PERIOD_NS - lab_start_ns
        rules = source.list_subscriber_rules(session)
        order_ns = 0
        for number, (frame, data) in enumerate(
            zip(
                frames,
                _change_all(local, trace.subscriber_places, rules),
                strict=True,
            )
        ):
            ts_ns = frame.ts_ns + shift_ns
            order_ns = max(order_ns, ts_ns)
            block = _make_packet_block(ts_ns, rewrite_frame(data, session))
            origin = FrameOrigin(source.name, session, number + 1)
            yield TimedBlock(order_ns, lane, number, ts_ns, block, origin)


def _find_all(frames: list[CapturedFrame], rules: list[Rule]) -> _Places:
    found: _Places = {}
    for index, frame in enumerate(frames):
        for rule_index, (form, old, _) in enumerate(rules):
            for place in find_places(frame.data, form, old):
                found.setdefault(index, []).append((rule_index, place))
    return found


def _change_all(
    frames: list[bytes],
    places: _Places,
    rules: list[Rule],
) -> list[bytes]:
    result = list(frames)
    for index, frame_places in places.items():
        mask = 0
        for rule_index, place in frame_places:
            try:
                mask ^= make_mask(place, rules[rule_index][2])
            except LengthChangeError as err:
                raise LargeTraceError(f"frame {index + 1}: {err}") from err
        result[index] = apply_mask(frames[index], mask)
    return result


def _make_block(kind: int, body: bytes) -> bytes:
    body += bytes(-len(body) % 4)
    length = struct.pack("<I", len(body) + 12)
    return struct.pack("<I", kind) + length + body + length


def _make_file_header() -> bytes:
    section = struct.pack("<IHHq", 0x1A2B3C4D, 1, 0, -1)
    # Option 9 with the value 9: the times are in nanoseconds.
    interface = struct.pack("<HHI", _ETHERNET, 0, _SNAPSHOT_LENGTH)
    interface += struct.pack("<HHB3xHH", 9, 1, 9, 0, 0)
    return _make_block(0x0A0D0D0A, section) + _make_block(1, interface)


def _make_packet_block(ts_ns: int, data: bytes) -> bytes:
    size = len(data)
    header = struct.pack(
        "<IIIII", 0, ts_ns >> 32, ts_ns & 0xFFFFFFFF, size, size
    )
    return _make_block(6, header + data)


def run(argv: list[str]) -> int:
    """Build the trace and return 0, or 1 with a message on an error."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--golden", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--size-mb", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        summary = write_large_trace(
            args.golden, args.output, args.size_mb * _MEGABYTE
        )
    except (PsimError, OSError) as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    sys.stdout.write(json.dumps(summary._asdict(), indent=2) + "\n")
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
