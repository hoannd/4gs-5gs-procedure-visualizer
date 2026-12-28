"""Write small capture files for the tests of the Wireshark adapters."""

import struct
from collections.abc import Sequence
from ipaddress import ip_address

# Link type of packets that start with their IP header.
RAW_IP = 101
UDP = 17
IP_IN_IP = 4
ICMP = 1


def build_pcap(packets: Sequence[bytes], *, cut_at: int = 65535) -> bytes:
    """Build a PCAP file with one packet each second."""
    head = struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, cut_at, RAW_IP)
    records = [
        struct.pack("<IIII", second, 0, len(packet[:cut_at]), len(packet))
        + packet[:cut_at]
        for second, packet in enumerate(packets, start=1)
    ]
    return head + b"".join(records)


def build_udp(source_port: int, destination_port: int, data: bytes) -> bytes:
    """Build a UDP packet without a checksum."""
    length = 8 + len(data)
    return struct.pack(">HHHH", source_port, destination_port, length, 0) + data


def build_ipv4(
    source: str, destination: str, payload: bytes, protocol: int = UDP
) -> bytes:
    """Build an IPv4 packet with a correct checksum."""
    head = struct.pack(
        ">BBHHHBBH4s4s",
        0x45,
        0,
        20 + len(payload),
        1,
        0,
        64,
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
