"""Test how S4 divides a trace."""

from collections.abc import Sequence
from pathlib import Path

import pytest

from psim_adapters.test.capture_files import (
    ICMP,
    TCP,
    build_ipv4,
    build_ngap_frame,
    build_pcapng,
    build_tcp,
    build_udp,
    split_ipv4,
)
from psim_adapters.wireshark.pcapng_reader import read_content, read_frames
from psim_adapters.wireshark.trace_lanes import PartSizes, read_lanes
from psim_adapters.wireshark.trace_parts import (
    TracePart,
    split_trace,
)

A, B, C = "192.0.2.1", "192.0.2.2", "192.0.2.3"
SIZES = PartSizes(
    undivided_frames=0,
    range_frames=4,
    connection_bytes=100,
    overlap=1,
    setup_frames=1,
)


def _udp(number: int) -> bytes:
    return build_ipv4(A, B, build_udp(2123, 2123, bytes([number])))


def _tcp(port: int, target: str = B, size: int = 40) -> bytes:
    return build_ipv4(A, target, build_tcp(port, 7777, 1, bytes(size)), TCP)


def _ngap(tsn: int) -> bytes:
    return build_ngap_frame([b"abc"], tsn=tsn)


def _split(
    tmp_path: Path, packets: Sequence[bytes], sizes: PartSizes = SIZES
) -> tuple[TracePart, ...]:
    trace = tmp_path / "trace.pcapng"
    trace.write_bytes(build_pcapng(packets, secrets=b"keys"))
    parts = split_trace(trace, tmp_path, read_lanes(trace, sizes))
    for part in parts:
        # The file has the frames that the numbers name, and all other blocks.
        assert [frame.data for frame in read_frames(part.path)] == [
            packets[number - 1] for number in part.numbers
        ]
        assert read_content(part.path) == (1, True)
    return parts


def _describe(parts: Sequence[TracePart]) -> list[tuple[list[int], list[int]]]:
    """Return the extra and the own frames of each part."""
    return [
        (
            list(part.numbers[: part.extra_count]),
            list(part.numbers[part.extra_count :]),
        )
        for part in parts
    ]


def test_given_small_trace_when_split_then_no_parts(tmp_path: Path) -> None:
    packets = [_udp(number) for number in range(5)]

    assert _split(tmp_path, packets, PartSizes(undivided_frames=5)) == ()
    assert _split(tmp_path, packets, PartSizes(undivided_frames=4)) != ()


def test_given_udp_when_split_then_range_starts_with_overlap(
    tmp_path: Path,
) -> None:
    parts = _split(tmp_path, [_udp(number) for number in range(6)])

    assert _describe(parts) == [([], [1, 2, 3, 4]), ([4], [5, 6])]
    assert not any(part.has_connections for part in parts)
    assert [parts[1].find_number(n) for n in (1, 2, 3)] == [None, 5, 6]


def test_given_association_when_split_then_range_has_its_start(
    tmp_path: Path,
) -> None:
    packets = [_udp(0), *(_ngap(tsn) for tsn in range(1, 6)), _udp(1)]

    assert _describe(_split(tmp_path, packets)) == [
        ([], [1, 2, 3, 4]),
        ([2, 4], [5, 6, 7]),
    ]


def test_given_association_that_ended_when_split_then_left_out(
    tmp_path: Path,
) -> None:
    packets = [_ngap(1), *(_udp(number) for number in range(5))]

    assert _describe(_split(tmp_path, packets))[1] == ([4], [5, 6])


def test_given_chunk_sent_again_when_split_then_range_has_the_first(
    tmp_path: Path,
) -> None:
    packets = [_ngap(tsn) for tsn in (1, 2, 3, 4, 5, 2)]

    assert _describe(_split(tmp_path, packets))[1] == ([1, 2, 4], [5, 6])


def test_given_connections_when_split_then_each_stays_whole(
    tmp_path: Path,
) -> None:
    packets = [_tcp(port) for port in (1, 2, 1, 3, 2, 1)]

    parts = _split(tmp_path, packets, PartSizes(0, connection_bytes=250))

    assert _describe(parts) == [([], [1, 3, 6]), ([], [2, 4, 5])]
    assert all(part.has_connections for part in parts)


def test_given_fragment_when_split_then_connections_of_hosts_together(
    tmp_path: Path,
) -> None:
    first, second = split_ipv4(_tcp(1), 32)
    packets = [_tcp(2), _tcp(1), first, second, _tcp(1, C, 200)]

    assert _describe(_split(tmp_path, packets)) == [
        ([], [1, 2, 3, 4]),
        ([], [5]),
    ]


def test_given_unclear_frames_when_split_then_they_stay_together(
    tmp_path: Path,
) -> None:
    icmp = build_ipv4(A, B, bytes(8), ICMP)

    (part,) = _split(tmp_path, [icmp, icmp])

    assert part.has_connections
    assert list(part.numbers) == [1, 2]


@pytest.mark.parametrize("count", [1, 3])
def test_given_large_trace_when_split_then_number_of_parts_has_a_limit(
    tmp_path: Path, count: int
) -> None:
    packets = [_udp(0)] * 9 + [_tcp(port) for port in range(9)]

    sizes = PartSizes(0, 1, 1, parts_max=count, overlap=0)

    assert len(_split(tmp_path, packets, sizes)) == 2 * count
