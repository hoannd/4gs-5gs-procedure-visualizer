"""Find the transport of a frame in its bytes, without a dissector.

S4 needs this to divide a trace before tshark reads it (SAD C.4.6). A frame
that this module does not understand is not lost: it stays with all other
frames of its kind, in their order.
"""

import struct
from collections.abc import Iterator
from typing import Final, NamedTuple

_ETHERNET: Final = 1
_IPV4: Final = 0x0800
_IPV6: Final = 0x86DD
_VLAN_TAGS: Final = frozenset({0x8100, 0x88A8})
_VLAN_LENGTH: Final = 4
# Where the EtherType is, by link type: Ethernet, and the two kinds of the
# capture on "any" interface of Linux.
_ETHERTYPE_OFFSETS: Final = {_ETHERNET: 12, 113: 14, 276: 0}
# Where the packet starts, for the same link types.
_PACKET_OFFSETS: Final = {_ETHERNET: 14, 113: 16, 276: 20}
# Link types of packets that start with their IP header.
_RAW_IP: Final = frozenset({12, 14, 101, 228, 229})

TCP: Final = 6
UDP: Final = 17
SCTP: Final = 132

_IPV4_HEADER_MIN: Final = 20
_IPV6_HEADER: Final = 40
_IPV6_FRAGMENT: Final = 44
_IPV6_OPTIONS: Final = frozenset({0, 43, 60})
_IPV4_FRAGMENT_BITS: Final = 0x3FFF
_PORTS_LENGTH: Final = 4

_SCTP_HEADER: Final = 12
_CHUNK_HEADER: Final = 4
# DATA and I-DATA. Both have the TSN after the header of the chunk.
_DATA_CHUNKS: Final = frozenset({0, 64})


class FrameTransport(NamedTuple):
    """The transport of a frame, and between which ends it is."""

    protocol: int
    # The two addresses, in the same order for both directions.
    hosts: bytes
    # The two ports in the order of `hosts`. A fragment has none.
    ports: bytes | None
    # Where the transport starts in the frame.
    offset: int


def find_transport(data: bytes, link_type: int) -> FrameTransport | None:
    """Return the outer transport of a frame, or None when it is not clear."""
    position = _find_packet(data, link_type)
    if position is None or position >= len(data):
        return None
    if data[position] >> 4 == 4:  # noqa: PLR2004 - version of IP
        return _read_ipv4(data, position)
    return _read_ipv6(data, position)


def list_data_chunks(data: bytes, transport: FrameTransport) -> Iterator[bytes]:
    """Return a key for each DATA chunk of an SCTP packet.

    A chunk that is sent again has the same key. The key has the ports, the
    verification tag and the TSN, as in the TSN analysis of Wireshark.
    """
    if transport.ports is None:
        return
    start = transport.offset
    head = data[start : start + 8]
    position = start + _SCTP_HEADER
    while position + 2 * _CHUNK_HEADER <= len(data):
        length = int.from_bytes(data[position + 2 : position + 4])
        if length < _CHUNK_HEADER:
            return
        if data[position] in _DATA_CHUNKS:
            yield head + data[position + 4 : position + 8]
        # Each chunk ends at a multiple of 4 bytes.
        position += length + (-length % 4)


def _find_packet(data: bytes, link_type: int) -> int | None:
    if link_type in _RAW_IP:
        return 0
    if link_type not in _ETHERTYPE_OFFSETS:
        return None
    place = _ETHERTYPE_OFFSETS[link_type]
    position = _PACKET_OFFSETS[link_type]
    kind = int.from_bytes(data[place : place + 2])
    while kind in _VLAN_TAGS:
        kind = int.from_bytes(data[position + 2 : position + 4])
        position += _VLAN_LENGTH
    return position if kind in {_IPV4, _IPV6} else None


def _read_ipv4(data: bytes, start: int) -> FrameTransport | None:
    if len(data) < start + _IPV4_HEADER_MIN:
        return None
    fragment = int.from_bytes(data[start + 6 : start + 8])
    return _build(
        data,
        data[start + 9],
        (data[start + 12 : start + 16], data[start + 16 : start + 20]),
        start + (data[start] & 0x0F) * 4,
        is_fragment=bool(fragment & _IPV4_FRAGMENT_BITS),
    )


def _read_ipv6(data: bytes, start: int) -> FrameTransport | None:
    if len(data) < start + _IPV6_HEADER:
        return None
    protocol = data[start + 6]
    position = start + _IPV6_HEADER
    is_fragment = False
    while protocol in _IPV6_OPTIONS or protocol == _IPV6_FRAGMENT:
        if len(data) < position + 8:
            return None
        size = 8
        if protocol == _IPV6_FRAGMENT:
            is_fragment = True
        else:
            size += data[position + 1] * 8
        protocol = data[position]
        position += size
    return _build(
        data,
        protocol,
        (data[start + 8 : start + 24], data[start + 24 : start + 40]),
        position,
        is_fragment=is_fragment,
    )


def _build(
    data: bytes,
    protocol: int,
    addresses: tuple[bytes, bytes],
    offset: int,
    *,
    is_fragment: bool,
) -> FrameTransport | None:
    if protocol not in {TCP, UDP, SCTP}:
        return None
    source, destination = addresses
    if is_fragment:
        hosts = b"".join(sorted(addresses))
        return FrameTransport(protocol, hosts, None, offset)
    if len(data) < offset + _PORTS_LENGTH:
        return None
    ports = struct.unpack_from("2s2s", data, offset)
    if (source, ports[0]) > (destination, ports[1]):
        source, destination = destination, source
        ports = (ports[1], ports[0])
    return FrameTransport(
        protocol, source + destination, ports[0] + ports[1], offset
    )
