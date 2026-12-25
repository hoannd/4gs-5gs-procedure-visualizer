"""Build small synthetic traces with signalling messages.

The identifiers are test values: PLMN 001 01 and the subscriber 0000000001.
The bytes come from this file only, not from a network.
"""

import struct
from collections.abc import Iterable
from typing import Final

S1AP_PORT: Final = 36412
NGAP_PORT: Final = 38412
_PPID: Final = {S1AP_PORT: 18, NGAP_PORT: 60}

_CORE_ADDRESS: Final = bytes([192, 0, 2, 1])
_RADIO_ADDRESS: Final = bytes([192, 0, 2, 2])

# Bits of the flags of an SCTP DATA chunk.
_LAST_FRAGMENT: Final = 1
_FIRST_FRAGMENT: Final = 2

# NAS-EPS: Attach reject with cause 3, plain.
EPS_ATTACH_REJECT: Final = bytes.fromhex("074403")
# NAS-5GS: Registration request with a SUCI of the null scheme, plain.
REGISTRATION_REQUEST: Final = bytes.fromhex(
    "7e004179000d0100f110f0ff00000000000010"
)
# A sequence number and a message authentication code without a meaning.
_MAC_AND_SEQUENCE: Final = bytes.fromhex("a1b2c3d400")
# Bytes that look like no NAS message.
CIPHERED_BYTES: Final = bytes.fromhex("c35a96e10f7bd8246d91be3352fa08c7")


def protect_eps_nas(header_type: int, payload: bytes) -> bytes:
    """Put a NAS-EPS security header in front of the payload."""
    return bytes([header_type << 4 | 0x07]) + _MAC_AND_SEQUENCE + payload


def protect_5gs_nas(header_type: int, payload: bytes) -> bytes:
    """Put a NAS-5GS security header in front of the payload."""
    return bytes([0x7E, header_type]) + _MAC_AND_SEQUENCE + payload


def build_security_mode_complete(container: bytes) -> bytes:
    """Build a plain Security mode complete with a NAS message container."""
    container_ie = b"\x71" + struct.pack("!H", len(container)) + container
    return bytes.fromhex("7e005e") + container_ie


def build_s1ap_downlink(nas: bytes) -> bytes:
    """Build an S1AP Downlink NAS Transport."""
    return _build_ap_message(11, ue_ids=(0, 8), nas_id=26, nas=nas)


def build_ngap_downlink(nas: bytes) -> bytes:
    """Build an NGAP Downlink NAS Transport."""
    return _build_ap_message(4, ue_ids=(10, 85), nas_id=38, nas=nas)


def build_sctp_frame(
    port: int, messages: Iterable[bytes], *, first_tsn: int = 1
) -> bytes:
    """Build one frame with one DATA chunk for each message."""
    chunks = b"".join(
        _build_data_chunk(
            port, message, first_tsn + i, _FIRST_FRAGMENT | _LAST_FRAGMENT
        )
        for i, message in enumerate(messages)
    )
    return _build_sctp_packet(port, chunks)


def build_fragmented_frames(port: int, message: bytes) -> list[bytes]:
    """Split one message over two frames."""
    middle = len(message) // 2
    parts = (
        (message[:middle], _FIRST_FRAGMENT),
        (message[middle:], _LAST_FRAGMENT),
    )
    return [
        _build_sctp_packet(port, _build_data_chunk(port, part, tsn, flags))
        for tsn, (part, flags) in enumerate(parts, start=1)
    ]


def build_pcap(frames: Iterable[bytes]) -> bytes:
    """Build a PCAP file with one frame for each second."""
    link_type_ethernet = 1
    header = struct.pack(
        "<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, link_type_ethernet
    )
    records = b"".join(
        struct.pack("<IIII", second, 0, len(frame), len(frame)) + frame
        for second, frame in enumerate(frames)
    )
    return header + records


def _build_ap_message(
    procedure: int, *, ue_ids: tuple[int, int], nas_id: int, nas: bytes
) -> bytes:
    """Build an initiating message with two UE identifiers and a NAS PDU.

    All lengths are below 128, so each needs one byte in aligned PER.
    """
    reject = 0
    ignore = 0x40
    ies = b"".join(
        struct.pack("!HBB", ie_id, reject, len(value)) + value
        for ie_id, value in (
            (ue_ids[0], b"\x00\x01"),
            (ue_ids[1], b"\x00\x01"),
            (nas_id, bytes([len(nas)]) + nas),
        )
    )
    content = b"\x00" + struct.pack("!H", 3) + ies
    return bytes([0, procedure, ignore, len(content)]) + content


def _build_data_chunk(port: int, data: bytes, tsn: int, flags: int) -> bytes:
    length = 16 + len(data)
    stream = 1
    sequence = 0
    chunk = struct.pack(
        "!BBHIHHI", 0, flags, length, tsn, stream, sequence, _PPID[port]
    )
    return chunk + data + bytes(-length % 4)


def _build_sctp_packet(port: int, chunks: bytes) -> bytes:
    """Put SCTP, IPv4 and Ethernet headers in front of the chunks.

    The checksums stay 0: Wireshark does not check them by default.
    """
    verification_tag = 1
    sctp = struct.pack("!HHII", port, port, verification_tag, 0) + chunks
    protocol_sctp = 132
    ipv4 = struct.pack(
        "!BBHHHBBH4s4s",
        0x45,
        0,
        20 + len(sctp),
        0,
        0,
        64,
        protocol_sctp,
        0,
        _CORE_ADDRESS,
        _RADIO_ADDRESS,
    )
    macs = bytes.fromhex("020000000002020000000001")
    return macs + b"\x08\x00" + ipv4 + sctp
