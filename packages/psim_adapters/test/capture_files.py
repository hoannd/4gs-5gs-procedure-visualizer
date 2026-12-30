"""Write small capture files for the tests of the Wireshark adapters."""

import struct
from collections.abc import Sequence
from ipaddress import ip_address

# Link type of packets that start with their IP header.
RAW_IP = 101
UDP = 17
TCP = 6
SCTP = 132
NGAP_PORT = 38412
_IPV6_FRAGMENT = 44
IP_IN_IP = 4
ICMP = 1
# Flags of a DATA chunk: it has the start of the message, the end, or both.
_FIRST = 2
_LAST = 1
_WHOLE = 3


def build_pcap(
    packets: Sequence[bytes],
    *,
    cut_at: int = 65535,
    times_us: Sequence[int] | None = None,
) -> bytes:
    """Build a PCAP file, normally with one packet each second."""
    if times_us is None:
        times_us = [second * 10**6 for second in range(1, len(packets) + 1)]
    head = struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, cut_at, RAW_IP)
    records = [
        struct.pack(
            "<IIII", *divmod(time, 10**6), len(packet[:cut_at]), len(packet)
        )
        + packet[:cut_at]
        for time, packet in zip(times_us, packets, strict=True)
    ]
    return head + b"".join(records)


def build_udp(source_port: int, destination_port: int, data: bytes) -> bytes:
    """Build a UDP packet without a checksum."""
    length = 8 + len(data)
    return struct.pack(">HHHH", source_port, destination_port, length, 0) + data


def build_tcp(
    source_port: int, destination_port: int, sequence: int, data: bytes
) -> bytes:
    """Build a TCP packet without a checksum."""
    flags = 0x5018  # Header of 20 bytes, PSH and ACK.
    head = struct.pack(
        ">HHIIHHHH",
        source_port,
        destination_port,
        sequence,
        1,
        flags,
        1024,
        0,
        0,
    )
    return head + data


def build_ipv4(  # noqa: PLR0913 - each has a normal value
    source: str,
    destination: str,
    payload: bytes,
    protocol: int = UDP,
    *,
    identification: int = 1,
    hop_limit: int = 64,
) -> bytes:
    """Build an IPv4 packet with a correct checksum."""
    head = struct.pack(
        ">BBHHHBBH4s4s",
        0x45,
        0,
        20 + len(payload),
        identification,
        0,
        hop_limit,
        protocol,
        0,
        ip_address(source).packed,
        ip_address(destination).packed,
    )
    total = sum(struct.unpack(">10H", head))
    total = (total & 0xFFFF) + (total >> 16)
    checksum = ~((total & 0xFFFF) + (total >> 16)) & 0xFFFF
    return head[:10] + struct.pack(">H", checksum) + head[12:] + payload


def build_ipv6(source: str, destination: str, payload: bytes) -> bytes:
    """Build an IPv6 packet that carries UDP."""
    return (
        struct.pack(">IHBB", 6 << 28, len(payload), UDP, 64)
        + ip_address(source).packed
        + ip_address(destination).packed
        + payload
    )


def build_block(order: str, kind: int, body: bytes) -> bytes:
    """Build one block of a PCAPNG file."""
    body += bytes(-len(body) % 4)
    length = 12 + len(body)
    return (
        struct.pack(f"{order}II", kind, length)
        + body
        + struct.pack(f"{order}I", length)
    )


def build_pcapng(
    packets: Sequence[bytes],
    *,
    secrets: bytes = b"",
    points: Sequence[int] | None = None,
    times_us: Sequence[int] | None = None,
) -> bytes:
    """Build a PCAPNG file, normally with one packet each second.

    `points` has the number of the interface of each packet.
    """
    if points is None:
        points = [0] * len(packets)
    if times_us is None:
        times_us = [second * 10**6 for second in range(1, len(packets) + 1)]
    head = struct.pack("<IHHq", 0x1A2B3C4D, 1, 0, -1)
    blocks = [
        build_block("<", 0x0A0D0D0A, head),
        *[build_block("<", 1, struct.pack("<HHI", RAW_IP, 0, 0))]
        * (max(points, default=0) + 1),
    ]
    if secrets:
        blocks.append(build_block("<", 10, secrets))
    for packet, point, time in zip(packets, points, times_us, strict=True):
        units = divmod(time, 1 << 32)
        size = len(packet)
        body = struct.pack("<IIIII", point, *units, size, size) + packet
        blocks.append(build_block("<", 6, body))
    return b"".join(blocks)


def split_ipv4(packet: bytes, size: int) -> list[bytes]:
    """Split a packet of `build_ipv4` into IP fragments."""
    head, data = packet[:20], packet[20:]
    fragments = []
    for offset in range(0, len(data), size):
        part = data[offset : offset + size]
        more = 0x2000 if offset + size < len(data) else 0
        fragments.append(
            head[:2]
            + struct.pack(">H", 20 + len(part))
            + head[4:6]
            + struct.pack(">H", more | offset // 8)
            + head[8:]
            + part
        )
    return fragments


def split_ipv6(packet: bytes, size: int, identification: int) -> list[bytes]:
    """Split a packet of `build_ipv6` into IP fragments."""
    head, data = packet[:40], packet[40:]
    fragments = []
    for offset in range(0, len(data), size):
        part = data[offset : offset + size]
        more = offset + size < len(data)
        fragments.append(
            head[:4]
            + struct.pack(">HB", 8 + len(part), _IPV6_FRAGMENT)
            + head[7:]
            + struct.pack(">BBHI", UDP, 0, offset | more, identification)
            + part
        )
    return fragments


def build_sctp(port: int, protocol_id: int, data: bytes, *, tsn: int) -> bytes:
    """Build an SCTP packet with one whole message, without its IP header."""
    head = struct.pack(">HHII", port, port, 1, 0)
    return head + _build_data_chunk(data, tsn, _WHOLE, protocol_id)


def build_ngap_frame(messages: Sequence[bytes], *, tsn: int = 1) -> bytes:
    """Build an IPv4 packet with one SCTP DATA chunk for each message."""
    chunks = b"".join(
        _build_data_chunk(item, tsn + number, _WHOLE)
        for number, item in enumerate(messages)
    )
    return _build_sctp(chunks)


def build_ngap_fragments(message: bytes, *, tsn: int = 1) -> list[bytes]:
    """Build two IPv4 packets with one half of a message in each."""
    half = len(message) // 2
    return [
        _build_sctp(_build_data_chunk(message[:half], tsn, _FIRST)),
        _build_sctp(_build_data_chunk(message[half:], tsn + 1, _LAST)),
    ]


def _build_data_chunk(
    data: bytes, tsn: int, flags: int, protocol_id: int = 60
) -> bytes:
    length = 16 + len(data)
    head = struct.pack(">BBHIHHI", 0, flags, length, tsn, 1, 0, protocol_id)
    return head + data + bytes(-len(data) % 4)


def _build_sctp(chunks: bytes) -> bytes:
    head = struct.pack(">HHII", NGAP_PORT, NGAP_PORT, 1, 0)
    return build_ipv4("192.0.2.1", "192.0.2.2", head + chunks, SCTP)


def build_ngap_downlink(ue: int, nas: bytes) -> bytes:
    """Build a Downlink NAS Transport. Both IDs of the UE are `ue`."""
    ies = b"".join(
        struct.pack(">HBB", number, 0, len(value)) + value
        for number, value in (
            (10, bytes([0, ue])),
            (85, bytes([0, ue])),
            (38, bytes([len(nas)]) + nas),
        )
    )
    content = b"\x00" + struct.pack(">H", 3) + ies
    return bytes([0, 4, 0x40, len(content)]) + content


def build_security_mode_command(sequence: int, *, algorithms: int) -> bytes:
    """Build a protected NAS-5GS Security Mode Command of the key set 0."""
    message = bytes.fromhex("7e005d") + bytes([algorithms])
    message += bytes.fromhex("0002e0e0")
    return _protect_nas(3, sequence, message)


def build_ciphered_nas(sequence: int) -> bytes:
    """Build a NAS-5GS message that nobody can read."""
    return _protect_nas(2, sequence, bytes.fromhex("c35a96e10f7bd8"))


def _protect_nas(header_type: int, sequence: int, message: bytes) -> bytes:
    # The code for the integrity changes with the sequence number.
    code = bytes([0xA1, 0xB2, 0xC3, sequence])
    return bytes([0x7E, header_type]) + code + bytes([sequence]) + message
