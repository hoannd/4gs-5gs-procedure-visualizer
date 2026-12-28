"""Change the client port of a frame and write its checksums again.

The lab traces have only Ethernet and IPv4 without options and fragments.
"""

from typing import Final

_ETHERNET_LENGTH: Final = 14
_IP_LENGTH: Final = 20
_TRANSPORT: Final = _ETHERNET_LENGTH + _IP_LENGTH
_IPV4_START: Final = b"\x08\x00\x45"
_FRAGMENT_BITS: Final = 0x3FFF

_TCP: Final = 6
_UDP: Final = 17
_SCTP: Final = 132
# Where each protocol has its checksum.
_CHECKSUM_OFFSETS: Final = {_TCP: 16, _UDP: 6}

_UDP_LENGTH: Final = 8
_GTPU_PORT: Final = 2152
_GTPU_USER_PACKET: Final = 0xFF
_GTPU_LENGTH: Final = 8
_GTPU_OPTIONS_LENGTH: Final = 4
_GTPU_OPTION_FLAGS: Final = 0x07
_GTPU_EXTENSION_FLAG: Final = 0x04

# Linux gives a client a port from this range.
_FIRST_CLIENT_PORT: Final = 32768
_CLIENT_PORT_COUNT: Final = 28232
# A step without a common factor with the count, so that no two sessions share
# a port. tshark knows an SCTP association by its ports and tags and not by its
# addresses, and all copies have the tags of the lab.
_PORT_STEP: Final = 137

_ONES: Final = 0xFFFF


class FrameError(ValueError):
    """A frame is not of the kind that this module can change."""


def check_frame(frame: bytes) -> None:
    """Refuse a frame that the other functions would damage.

    Raises:
        FrameError: The frame has another structure.
    """
    if frame[12:15] != _IPV4_START:
        raise FrameError("not Ethernet with IPv4 without options")
    if _read_number(frame, 20) & _FRAGMENT_BITS:
        raise FrameError("a fragment of an IPv4 packet")
    if frame[23] not in (_TCP, _UDP, _SCTP):
        raise FrameError(f"IP protocol {frame[23]}")
    if frame[23] == _SCTP and any(frame[_TRANSPORT + 8 : _TRANSPORT + 12]):
        # The lab leaves this checksum to the network card, so it is 0.
        raise FrameError("SCTP with a checksum")


def move_client_port(port: int, session: int) -> int:
    """Return the port of a client in one session."""
    if port < _FIRST_CLIENT_PORT:
        return port
    offset = port - _FIRST_CLIENT_PORT + session * _PORT_STEP
    return _FIRST_CLIENT_PORT + offset % _CLIENT_PORT_COUNT


def rewrite_frame(frame: bytes, session: int) -> bytes:
    """Return the frame with the ports of a session and with new checksums."""
    data = bytearray(frame)
    protocol = data[23]
    if protocol in (_TCP, _SCTP):
        for offset in (_TRANSPORT, _TRANSPORT + 2):
            port = move_client_port(_read_number(data, offset), session)
            data[offset : offset + 2] = port.to_bytes(2)
    _write_ip_checksum(data, _ETHERNET_LENGTH)
    if protocol == _SCTP:
        return bytes(data)
    if protocol == _UDP:
        inner = _find_user_packet(data)
        if inner is not None:
            _write_ip_checksum(data, inner)
    end = _ETHERNET_LENGTH + _read_number(data, _ETHERNET_LENGTH + 2)
    offset = _TRANSPORT + _CHECKSUM_OFFSETS[protocol]
    data[offset : offset + 2] = bytes(2)
    addresses = data[26:_TRANSPORT]
    length = (end - _TRANSPORT).to_bytes(4)
    checksum = _compute_checksum(
        addresses + protocol.to_bytes(4) + length + data[_TRANSPORT:end]
    )
    # A UDP checksum of 0 means that there is none.
    if protocol == _UDP and checksum == 0:
        checksum = _ONES
    data[offset : offset + 2] = checksum.to_bytes(2)
    return bytes(data)


def _read_number(data: bytes | bytearray, offset: int) -> int:
    return int.from_bytes(data[offset : offset + 2])


def _write_ip_checksum(data: bytearray, start: int) -> None:
    offset = start + 10
    data[offset : offset + 2] = bytes(2)
    checksum = _compute_checksum(data[start : start + _IP_LENGTH])
    data[offset : offset + 2] = checksum.to_bytes(2)


def _compute_checksum(data: bytes | bytearray) -> int:
    # The sum of RFC 1071 is the remainder of the division by 65535.
    value = int.from_bytes(data) << (len(data) % 2 * 8)
    return (_ONES - value % _ONES) % _ONES


def _find_user_packet(data: bytearray) -> int | None:
    """Return where the IP packet inside a GTP-U packet starts."""
    start = _TRANSPORT + _UDP_LENGTH
    if (
        _read_number(data, _TRANSPORT + 2) != _GTPU_PORT
        or data[start + 1] != _GTPU_USER_PACKET
    ):
        return None
    flags = data[start]
    position = start + _GTPU_LENGTH
    if flags & _GTPU_OPTION_FLAGS:
        position += _GTPU_OPTIONS_LENGTH
    if flags & _GTPU_EXTENSION_FLAG:
        # The last byte of each header names the next one, 0 is the packet.
        while data[position - 1]:
            position += data[position] * 4
    return position
