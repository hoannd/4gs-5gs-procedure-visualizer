"""Test which frames are one packet at two capture points."""

from collections.abc import Sequence
from pathlib import Path

import pytest

from psim_adapters.test.capture_files import (
    TCP,
    build_ipv4,
    build_ngap_frame,
    build_pcapng,
    build_tcp,
    build_udp,
    split_ipv4,
)
from psim_adapters.wireshark import frame_copies
from psim_adapters.wireshark.trace_lanes import PartSizes, read_lanes

A, B = "192.0.2.1", "192.0.2.2"
MESSAGE = build_ngap_frame([b"abc"], tsn=1)


def _tcp(sequence: int, data: bytes, ends: tuple[str, str] = (A, B)) -> bytes:
    return build_ipv4(*ends, build_tcp(4000, 4000, sequence, data), TCP)


SEGMENT = _tcp(1, b"abc")


def _find(
    directory: Path, *frames: tuple[int, bytes]
) -> dict[int, list[tuple[int, int]]]:
    """Return the copies as (frame, point), by the frame of the original."""
    trace = directory / "trace.pcapng"
    trace.write_bytes(
        build_pcapng(
            [packet for _, packet in frames],
            points=[point for point, _ in frames],
        )
    )
    copies = read_lanes(trace, PartSizes()).copies
    found: dict[int, list[tuple[int, int]]] = {}
    for number in range(1, len(frames) + 1):
        for copy in copies.find(number):
            # The packets of the file are one second apart.
            assert copy.ts == copy.frame * 10**9
            found.setdefault(number, []).append(
                (copy.frame, copy.capture_point)
            )
    return found


@pytest.mark.parametrize("packet", [MESSAGE, SEGMENT])
def test_given_packet_at_three_points_when_read_then_first_is_original(
    packet: bytes, tmp_path: Path
) -> None:
    other = _tcp(9, b"d")
    frames = [(1, packet), (0, other), (0, packet), (2, packet), (1, other)]

    assert _find(tmp_path, *frames) == {1: [(3, 0), (4, 2)], 2: [(5, 1)]}


@pytest.mark.parametrize("packet", [MESSAGE, SEGMENT])
def test_given_packet_sent_again_when_read_then_no_second_copy(
    packet: bytes, tmp_path: Path
) -> None:
    frames = [(0, packet), (1, packet), (0, packet), (1, packet)]

    assert _find(tmp_path, *frames) == {1: [(2, 1)]}


@pytest.mark.parametrize(
    ("first", "second"),
    [
        pytest.param(
            MESSAGE, build_ngap_frame([b"abc"], tsn=2), id="next_number"
        ),
        pytest.param(
            MESSAGE, build_ngap_frame([b"abc", b"d"]), id="other_chunks"
        ),
        pytest.param(SEGMENT, _tcp(1, b"abcd"), id="other_length"),
        pytest.param(SEGMENT, _tcp(4, b"abc"), id="next_segment"),
        pytest.param(
            SEGMENT, _tcp(1, b"abc", ("192.0.2.3", B)), id="other_host"
        ),
        pytest.param(_tcp(1, b""), _tcp(1, b""), id="no_data"),
        pytest.param(build_ngap_frame([]), build_ngap_frame([]), id="no_chunk"),
        # The record of the message tells the copies in UDP.
        pytest.param(
            *[build_ipv4(A, B, build_udp(1, 2, b"abc"))] * 2, id="udp"
        ),
        pytest.param(*[split_ipv4(SEGMENT, 16)[0]] * 2, id="fragment"),
    ],
)
def test_given_other_packet_when_read_then_no_copy(
    first: bytes, second: bytes, tmp_path: Path
) -> None:
    assert _find(tmp_path, (0, first), (1, second)) == {}


def test_given_one_point_when_read_then_no_copy(tmp_path: Path) -> None:
    assert _find(tmp_path, (0, MESSAGE), (0, MESSAGE)) == {}


def _read_distance(
    directory: Path, distance: int
) -> dict[int, list[tuple[int, int]]]:
    others: Sequence[tuple[int, bytes]] = [
        (0, _tcp(10 * number, b"x")) for number in range(1, distance + 1)
    ]
    return _find(directory, (0, SEGMENT), *others, (1, SEGMENT))


def test_given_long_trace_when_read_then_memory_has_a_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(frame_copies, "_KNOWN_PACKETS", 4)

    assert _read_distance(tmp_path, 4) == {1: [(6, 1)]}
    assert _read_distance(tmp_path, 8) == {}
