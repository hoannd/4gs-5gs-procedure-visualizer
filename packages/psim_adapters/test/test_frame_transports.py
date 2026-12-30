"""Test the transport of a frame, as S4 finds it without a dissector."""

import struct

import pytest

from psim_adapters.test.capture_files import (
    ICMP,
    RAW_IP,
    TCP,
    build_ipv4,
    build_ipv6,
    build_ngap_frame,
    build_tcp,
    build_udp,
    split_ipv4,
    split_ipv6,
)
from psim_adapters.wireshark.frame_transports import (
    UDP,
    find_transport,
    list_data_chunks,
)

ETHERNET = 1
LINUX_SLL = 113
LINUX_SLL2 = 276
A, B = "192.0.2.1", "192.0.2.2"
REQUEST = build_ipv4(A, B, build_tcp(4000, 7777, 1, b"a"), TCP)
ANSWER = build_ipv4(B, A, build_tcp(7777, 4000, 1, b"b"), TCP)
IPV4_TYPE = b"\x08\x00"


def test_given_both_directions_when_found_then_same_connection() -> None:
    first, second = (find_transport(p, RAW_IP) for p in (REQUEST, ANSWER))

    assert first == second
    assert first is not None
    assert (first.protocol, first.offset) == (TCP, 20)


@pytest.mark.parametrize(
    ("link_type", "head"),
    [
        (ETHERNET, bytes(12) + IPV4_TYPE),
        (ETHERNET, bytes(12) + b"\x81\x00\x00\x05" + IPV4_TYPE),
        (LINUX_SLL, bytes(14) + IPV4_TYPE),
        (LINUX_SLL2, IPV4_TYPE + bytes(18)),
    ],
)
def test_given_link_type_when_found_then_same_connection(
    link_type: int, head: bytes
) -> None:
    found = find_transport(head + REQUEST, link_type)
    expected = find_transport(REQUEST, RAW_IP)

    assert found is not None
    assert expected is not None
    assert found == expected._replace(offset=len(head) + 20)


def test_given_ipv6_when_found_then_fragments_have_no_ports() -> None:
    packet = build_ipv6("2001:db8::1", "2001:db8::2", build_udp(1, 2, bytes(9)))
    whole = find_transport(packet, RAW_IP)
    first, last = (find_transport(p, RAW_IP) for p in split_ipv6(packet, 16, 7))

    assert whole is not None
    assert first is not None
    assert whole.ports == b"\x00\x01\x00\x02"
    assert first == last == (UDP, whole.hosts, None, 48)


def test_given_ipv4_fragments_when_found_then_no_ports() -> None:
    whole = find_transport(REQUEST, RAW_IP)
    parts = [find_transport(p, RAW_IP) for p in split_ipv4(REQUEST, 16)]

    assert whole is not None
    assert parts == [whole._replace(ports=None)] * 2


@pytest.mark.parametrize(
    ("data", "link_type"),
    [
        pytest.param(b"", RAW_IP, id="empty"),
        pytest.param(REQUEST[:12], RAW_IP, id="cut_address"),
        pytest.param(REQUEST[:22], RAW_IP, id="cut_ports"),
        pytest.param(b"\x60" + bytes(20), RAW_IP, id="cut_ipv6"),
        pytest.param(build_ipv4(A, B, bytes(8), ICMP), RAW_IP, id="icmp"),
        pytest.param(bytes(12) + b"\x08\x06" + bytes(28), ETHERNET, id="arp"),
        pytest.param(REQUEST, 147, id="unknown_link_type"),
    ],
)
def test_given_unclear_frame_when_found_then_none(
    data: bytes, link_type: int
) -> None:
    assert find_transport(data, link_type) is None


def test_given_data_chunks_when_listed_then_key_has_tsn() -> None:
    frame = build_ngap_frame([b"abc", b"d"], tsn=9)
    transport = find_transport(frame, RAW_IP)

    assert transport is not None
    head = frame[20:28]
    assert list(list_data_chunks(frame, transport)) == [
        head + struct.pack(">I", tsn) for tsn in (9, 10)
    ]


def test_given_padding_when_listed_then_no_chunk() -> None:
    frame = build_ngap_frame([]) + bytes(20)
    transport = find_transport(frame, RAW_IP)

    assert transport is not None
    assert list(list_data_chunks(frame, transport)) == []
