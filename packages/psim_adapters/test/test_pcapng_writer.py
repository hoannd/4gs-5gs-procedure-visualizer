from pathlib import Path

from psim_adapters.test.capture_files import (
    IP_IN_IP,
    SCTP,
    build_ipv4,
    build_ngap_frame,
    build_pcapng,
    build_udp,
    split_ipv4,
)
from psim_adapters.wireshark.pcapng_reader import read_content, read_frames
from psim_adapters.wireshark.pcapng_writer import copy_transport

A, B = "192.0.2.1", "192.0.2.2"


def test_given_transport_when_copied_then_only_its_outer_frames(
    tmp_path: Path,
) -> None:
    message = build_ngap_frame([bytes(40)])
    fragments = split_ipv4(message, 24)
    packets = [
        build_ipv4(A, B, build_udp(1, 2, b"a")),
        message,
        build_ipv4(A, B, message, IP_IN_IP),
        *fragments,
        b"no packet",
    ]
    source, target = tmp_path / "source.pcapng", tmp_path / "target.pcapng"
    source.write_bytes(build_pcapng(packets, secrets=b"keys"))

    numbers = copy_transport(source, target, SCTP)

    assert list(numbers) == [2, *range(4, 4 + len(fragments))]
    assert [frame.data for frame in read_frames(target)] == [
        packets[number - 1] for number in numbers
    ]
    assert read_content(target) == (1, True)
