"""Test which frames of a large trace sharkd gets."""

from collections.abc import Sequence
from pathlib import Path

import pytest

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.test.capture_files import (
    TCP,
    build_ipv4,
    build_ngap_frame,
    build_pcapng,
    build_tcp,
    build_udp,
)
from psim_adapters.wireshark.pcapng_reader import read_content, read_frames
from psim_adapters.wireshark.trace_cut import TraceCutter
from psim_adapters.wireshark.trace_lanes import PartSizes
from psim_core.model import MessageRecord
from psim_core.model.message_record import Transport
from psim_core.test.signalling_samples import build_release

RECORD = build_release()[0]
SIZES = PartSizes(overlap=1, setup_frames=1)


def _udp(number: int) -> bytes:
    data = build_udp(2123, 2123, bytes([number]))
    return build_ipv4("192.0.2.1", "192.0.2.2", data)


def _tcp(port: int) -> bytes:
    data = build_tcp(port, 7777, 1, bytes(40))
    return build_ipv4("192.0.2.1", "192.0.2.2", data, TCP)


def _record(
    frame: int, transport: Transport, body_frame: int | None = None
) -> MessageRecord:
    return RECORD.model_copy(
        update={
            "frame": frame,
            "transport": transport,
            "body_frame": body_frame,
        }
    )


def _cut(
    tmp_path: Path,
    packets: Sequence[bytes],
    records: Sequence[MessageRecord],
    frames_min: int = 1,
) -> list[int] | None:
    trace = tmp_path / "trace.pcapng"
    trace.write_bytes(build_pcapng(packets, secrets=b"keys"))
    area = TemporaryArea(tmp_path / "temporary")
    cutter = TraceCutter(area, frames_min, SIZES)
    with cutter.open(trace, len(packets), records) as file:
        if file.numbers is None:
            assert file.path == trace
            return None
        assert [frame.data for frame in read_frames(file.path)] == [
            packets[number - 1] for number in file.numbers
        ]
        assert read_content(file.path) == (1, True)
        return list(file.numbers)


def test_given_messages_when_cut_then_their_time_and_connections(
    tmp_path: Path,
) -> None:
    packets = [
        _tcp(1),
        _tcp(2),
        *(_udp(number) for number in range(6)),
        _tcp(2),
        _tcp(1),
    ]
    udp = [_record(5, Transport.UDP), _record(6, Transport.UDP)]

    # One frame more on each side of the range.
    assert _cut(tmp_path, packets, udp) == [4, 5, 6, 7]
    tcp = _record(1, Transport.TCP)
    assert _cut(tmp_path, packets, [tcp]) == [1, 10]
    body = _record(1, Transport.TCP, body_frame=9)
    assert _cut(tmp_path, packets, [body]) == [1, 2, 9, 10]
    assert _cut(tmp_path, packets, [*udp, tcp]) == [1, 4, 5, 6, 7, 10]


def test_given_association_when_cut_then_its_start_and_first_chunks(
    tmp_path: Path,
) -> None:
    packets = [build_ngap_frame([b"abc"], tsn=n) for n in (1, 2, 3, 4, 5, 2)]

    assert _cut(tmp_path, packets, [_record(6, Transport.SCTP)]) == [1, 2, 5, 6]


@pytest.mark.parametrize(
    ("frames_min", "transport"),
    [
        pytest.param(4, Transport.UDP, id="small_trace"),
        pytest.param(1, Transport.TCP, id="connection_in_udp_tunnel"),
    ],
)
def test_given_no_safe_or_useful_cut_when_opened_then_whole_trace(
    tmp_path: Path, frames_min: int, transport: Transport
) -> None:
    packets = [_udp(number) for number in range(3)]

    assert _cut(tmp_path, packets, [_record(2, transport)], frames_min) is None
