"""Write the blocks of a PCAPNG file that `pcapng_reader` has read."""

import struct
from array import array
from collections.abc import Collection, Sequence
from pathlib import Path
from typing import BinaryIO

from psim_adapters.wireshark.frame_transports import find_transport
from psim_adapters.wireshark.pcapng_reader import Block, read_blocks_and_frames


def write_block(target: BinaryIO, block: Block) -> None:
    """Write one block with its length before and after the body."""
    length = struct.pack(f"{block.order}I", len(block.body) + 12)
    kind = struct.pack(f"{block.order}I", block.kind)
    target.write(kind + length + block.body + length)


def copy_without_frames(
    source: Path, target: Path, dropped: Collection[int]
) -> None:
    """Copy a file without some frames. The first frame has the number 1.

    Raises:
        ToolError: The source is not a complete PCAPNG file.
    """
    number = 0
    with target.open("wb") as file:
        for block, frame in read_blocks_and_frames(source):
            if frame is not None:
                number += 1
                if number in dropped:
                    continue
            write_block(file, block)


def copy_transport(source: Path, target: Path, protocol: int) -> array[int]:
    """Copy the frames with one outer transport, and all other blocks.

    An IP fragment counts too. A frame with the transport in a tunnel does
    not.

    Args:
        source: The file to read.
        target: The new file.
        protocol: The IP protocol number of the transport.

    Returns:
        The number in the source of each frame of the new file.

    Raises:
        ToolError: The source is not a complete PCAPNG file.
    """
    number = 0
    kept = array("I")
    with target.open("wb") as file:
        for block, frame in read_blocks_and_frames(source):
            if frame is not None:
                number += 1
                transport = find_transport(frame.data, frame.link_type)
                if transport is None or transport.protocol != protocol:
                    continue
                kept.append(number)
            write_block(file, block)
    return kept


def copy_frames(source: Path, target: Path, kept: Sequence[int]) -> None:
    """Copy some frames, and all other blocks.

    Args:
        source: The file to read.
        target: The new file.
        kept: Numbers of the frames, in their order.

    Raises:
        ToolError: The source is not a complete PCAPNG file.
    """
    number = 0
    waiting = iter(kept)
    wanted = next(waiting, None)
    with target.open("wb") as file:
        for block, frame in read_blocks_and_frames(source):
            if frame is not None:
                number += 1
                if number != wanted:
                    continue
                wanted = next(waiting, None)
            write_block(file, block)
