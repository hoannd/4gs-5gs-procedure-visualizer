"""Read the frames of a PCAPNG file that a program of Wireshark wrote.

`trace_id` needs the exact bytes, the time in nanoseconds and the interface
of each frame. tshark would need a pass over all dissectors for that.
"""

import struct
from collections.abc import Iterator
from pathlib import Path
from typing import BinaryIO, Final, NamedTuple

from psim_core.model.errors import ToolError
from psim_core.model.identifiers import CapturedFrame

_SECTION_HEADER: Final = 0x0A0D0D0A
INTERFACE_BLOCK: Final = 0x00000001
_ENHANCED_PACKET: Final = 0x00000006
_DECRYPTION_SECRETS: Final = 0x0000000A
# These two have a packet without its time or in an old form. The programs
# that make our files do not write them.
_REFUSED: Final = frozenset({0x00000002, 0x00000003})

_LITTLE_ENDIAN_MAGIC: Final = b"\x4d\x3c\x2b\x1a"
_BIG_ENDIAN_MAGIC: Final = b"\x1a\x2b\x3c\x4d"
_OPTION_TIME_RESOLUTION: Final = 9
_OPTION_TIME_OFFSET: Final = 14
_NANOSECONDS: Final = 10**9


class Block(NamedTuple):
    """One block of the file, in the byte order of its section."""

    order: str
    kind: int
    body: bytes


class _Interface(NamedTuple):
    link_type: int
    units_per_second: int
    offset_seconds: int


class CaptureContent(NamedTuple):
    """What a file has besides its frames."""

    interface_count: int
    has_secrets: bool


def read_content(path: Path) -> CaptureContent:
    """Count the interfaces of a file and look for keys in it.

    Raises:
        ToolError: The file is not a complete PCAPNG file.
    """
    kinds = [block.kind for block in read_blocks(path)]
    return CaptureContent(
        kinds.count(INTERFACE_BLOCK), _DECRYPTION_SECRETS in kinds
    )


def read_frames(path: Path) -> Iterator[CapturedFrame]:
    """Return the frames in the order of the file.

    Raises:
        ToolError: The file is not a complete PCAPNG file.
    """
    return (frame for _, frame in read_blocks_and_frames(path) if frame)


def read_blocks_and_frames(
    path: Path,
) -> Iterator[tuple[Block, CapturedFrame | None]]:
    """Return each block, and its frame when it has one.

    Raises:
        ToolError: The file is not a complete PCAPNG file.
    """
    interfaces: list[_Interface] = []
    first_of_section = 0
    for block in read_blocks(path):
        frame = None
        if block.kind == _SECTION_HEADER:
            # Each section counts its interfaces from 0.
            first_of_section = len(interfaces)
        elif block.kind == INTERFACE_BLOCK:
            interfaces.append(_parse_interface(block))
        elif block.kind == _ENHANCED_PACKET:
            frame = _parse_packet(block, interfaces, first_of_section)
        elif block.kind in _REFUSED:
            raise ToolError(f"{path.name} has a packet block without a time")
        yield block, frame


def read_blocks(path: Path) -> Iterator[Block]:
    """Return the blocks in the order of the file.

    Raises:
        ToolError: The file is not a complete PCAPNG file.
    """
    order = ""
    with path.open("rb") as file:
        while head := file.read(8):
            if head[:4] == _SECTION_HEADER.to_bytes(4):
                magic = file.read(4)
                if magic not in {_LITTLE_ENDIAN_MAGIC, _BIG_ENDIAN_MAGIC}:
                    raise ToolError(f"{path.name} is not a PCAPNG file")
                order = "<" if magic == _LITTLE_ENDIAN_MAGIC else ">"
                file.seek(-4, 1)
            if not order or len(head) != 8:  # noqa: PLR2004 - as read above
                raise ToolError(f"{path.name} is not a PCAPNG file")
            kind, length = struct.unpack(f"{order}II", head)
            yield Block(order, kind, _read_body(file, order, length))


def _read_body(file: BinaryIO, order: str, length: int) -> bytes:
    # A block has its type, its length, the body, and its length again.
    body = file.read(max(length - 12, 0))
    if file.read(4) != struct.pack(f"{order}I", length) or length % 4:
        raise ToolError("a block of the PCAPNG file is damaged")
    return body


def _parse_interface(block: Block) -> _Interface:
    link_type: int = struct.unpack_from(f"{block.order}H", block.body)[0]
    units_per_second = 10**6
    offset_seconds = 0
    for code, value in iterate_options(block, 8):
        if code == _OPTION_TIME_RESOLUTION:
            # The high bit selects a power of 2 in place of a power of 10.
            base = 2 if value[0] & 0x80 else 10
            units_per_second = base ** (value[0] & 0x7F)
        elif code == _OPTION_TIME_OFFSET:
            offset_seconds = struct.unpack(f"{block.order}q", value)[0]
    return _Interface(link_type, units_per_second, offset_seconds)


def iterate_options(block: Block, start: int) -> Iterator[tuple[int, bytes]]:
    """Return the code and the value of each option from a position on."""
    position = start
    while position + 4 <= len(block.body):
        code, length = struct.unpack_from(
            f"{block.order}HH", block.body, position
        )
        if code == 0:
            return
        position += 4
        yield code, block.body[position : position + length]
        # Each value ends at a multiple of 4 bytes.
        position += length + (-length % 4)


def _parse_packet(
    block: Block, interfaces: list[_Interface], first_of_section: int
) -> CapturedFrame:
    number, high, low, stored, original = struct.unpack_from(
        f"{block.order}IIIII", block.body
    )
    interface_id = first_of_section + number
    data = block.body[20 : 20 + stored]
    if interface_id >= len(interfaces) or len(data) != stored:
        raise ToolError("a packet of the PCAPNG file is damaged")
    interface = interfaces[interface_id]
    units = (high << 32) | low
    return CapturedFrame(
        ts_ns=interface.offset_seconds * _NANOSECONDS
        + units * _NANOSECONDS // interface.units_per_second,
        interface_id=interface_id,
        link_type=interface.link_type,
        original_length=original,
        data=data,
    )
