"""Write the derived trace of S3 as a PCAPNG file (SAD C.3.5).

The adapter copies each block of the merged file. Only the packet blocks of
the changed frames are new, so the times and the interfaces stay exact.
"""

import struct
from collections.abc import Iterable, Iterator, Sequence
from contextlib import contextmanager
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import BinaryIO, Final

from psim_adapters.wireshark.pcapng_reader import (
    Block,
    iterate_options,
    read_blocks_and_frames,
)
from psim_core.decoding.ports.for_writing_derived_traces import (
    DerivedCapture,
    FrameChange,
)
from psim_core.model.errors import ToolError
from psim_core.model.identifiers import CapturedFrame, compute_trace_id

_OPTION_END: Final = 0
_OPTION_COMMENT: Final = 1
# The packet data starts after five numbers of 4 bytes.
_DATA_START: Final = 20


class PcapngDerivedTracesAdapter:
    """Adapter of ForWritingDerivedTraces."""

    @contextmanager
    def write(
        self, source: Path, changes: Iterable[FrameChange]
    ) -> Iterator[DerivedCapture]:
        """Copy the trace and change the frames that `changes` names."""
        missed: list[FrameChange] = []
        with TemporaryDirectory(prefix="psim-derive-") as name:
            path = Path(name) / "derived.pcapng"
            with path.open("wb") as target:
                # The hash reads each frame while it goes to the file.
                trace_id = compute_trace_id(
                    _copy_frames(source, target, changes, missed)
                )
            yield DerivedCapture(path, trace_id, tuple(missed))


def _copy_frames(
    source: Path,
    target: BinaryIO,
    changes: Iterable[FrameChange],
    missed: list[FrameChange],
) -> Iterator[CapturedFrame]:
    """Write all blocks and yield the frames as they are in the new file."""
    groups = groupby(changes, key=lambda change: change.frame)
    # Read a group before the next one starts, as `groupby` wants it.
    waiting = ((number, tuple(group)) for number, group in groups)
    wanted = next(waiting, None)
    number = 0
    for block, frame in read_blocks_and_frames(source):
        if frame is None:
            _write_block(target, block)
            continue
        number += 1
        if wanted is None or wanted[0] != number:
            _write_block(target, block)
            yield frame
            continue
        data, done = _change_data(frame.data, wanted[1], missed)
        wanted = next(waiting, None)
        if done:
            block = _change_block(block, data, done)  # noqa: PLW2901
        _write_block(target, block)
        yield frame._replace(data=data)
    if wanted is not None:
        raise ToolError(f"no frame {wanted[0]} at its place in {source.name}")


def _change_data(
    data: bytes, changes: Sequence[FrameChange], missed: list[FrameChange]
) -> tuple[bytes, list[FrameChange]]:
    done = []
    for change in changes:
        if len(change.old) != len(change.new):
            raise ToolError("a change must keep the length of the frame")
        # An earlier change of equal bytes is not found again.
        position = data.find(change.old)
        if position < 0:
            missed.append(change)
            continue
        end = position + len(change.old)
        data = data[:position] + change.new + data[end:]
        done.append(change)
    return data, done


def _change_block(
    block: Block, data: bytes, changes: Sequence[FrameChange]
) -> Block:
    """Return the packet block with other data and with the comments."""
    options = [
        *iterate_options(block, _DATA_START + len(data) + (-len(data) % 4)),
        # Two messages of one context need the comment only once.
        *(
            (_OPTION_COMMENT, comment.encode())
            for comment in dict.fromkeys(change.comment for change in changes)
        ),
        (_OPTION_END, b""),
    ]
    body = block.body[:_DATA_START] + _pad(data)
    for code, value in options:
        body += struct.pack(f"{block.order}HH", code, len(value)) + _pad(value)
    return block._replace(body=body)


def _pad(data: bytes) -> bytes:
    return data + bytes(-len(data) % 4)


def _write_block(target: BinaryIO, block: Block) -> None:
    length = struct.pack(f"{block.order}I", len(block.body) + 12)
    kind = struct.pack(f"{block.order}I", block.kind)
    target.write(kind + length + block.body + length)
