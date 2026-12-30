import struct
from collections.abc import Sequence
from contextlib import AbstractContextManager
from pathlib import Path

import pytest

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.test.capture_files import build_block
from psim_adapters.wireshark.pcapng_derived_traces_adapter import (
    PcapngDerivedTracesAdapter,
)
from psim_adapters.wireshark.pcapng_reader import (
    iterate_options,
    read_blocks,
    read_frames,
)
from psim_core.decoding.ports.for_writing_derived_traces import (
    DerivedCapture,
    FrameChange,
)
from psim_core.model.errors import ToolError
from psim_core.model.identifiers import compute_trace_id

PACKET = 6
NAME_RESOLUTION = 4


def _option(order: str, code: int, value: bytes) -> bytes:
    head = struct.pack(f"{order}HH", code, len(value))
    return head + value + bytes(-len(value) % 4)


def _build_trace(order: str, *packets: bytes, options: bytes = b"") -> bytes:
    """Build a file with one interface, one second between two packets."""
    trace = build_block(
        order,
        0x0A0D0D0A,
        struct.pack(f"{order}IHHq", 0x1A2B3C4D, 1, 0, -1),
    )
    trace += build_block(order, 1, struct.pack(f"{order}HHI", 101, 0, 0))
    for second, data in enumerate(packets, start=1):
        head = struct.pack(
            f"{order}IIIII", 0, 0, second * 10**6, len(data), len(data) + 9
        )
        padding = bytes(-len(data) % 4)
        trace += build_block(order, PACKET, head + data + padding + options)
    return trace + build_block(order, NAME_RESOLUTION, b"end of file!")


def _change(
    frame: int, old: bytes, new: bytes, comment: str = "why"
) -> FrameChange:
    return FrameChange(frame, old, new, "nas-0001", comment)


def _write(
    source: Path, changes: Sequence[FrameChange]
) -> AbstractContextManager[DerivedCapture]:
    area = TemporaryArea(source.parent / "temporary")
    return PcapngDerivedTracesAdapter(area).write(source, changes)


@pytest.fixture
def source(tmp_path: Path) -> Path:
    return tmp_path / "merged.pcapng"


@pytest.mark.parametrize("order", ["<", ">"])
def test_given_changes_when_written_then_only_their_bytes_differ(
    order: str, source: Path
) -> None:
    options = _option(order, 2, b"\1\0\0\0") + _option(order, 0, b"")
    source.write_bytes(
        _build_trace(order, b"first", b"ab-ab-cd", b"third", options=options)
    )
    changes = [
        _change(2, b"cd", b"zd"),
        _change(2, b"ab", b"xb"),
        _change(2, b"ab", b"yb"),
        _change(3, b"third", b"THIRD", "other"),
    ]

    with _write(source, changes) as derived:
        before, after = list(read_frames(source)), list(read_frames(derived[0]))
        blocks = list(read_blocks(derived.path))
        comments = [
            [item for item in iterate_options(block, 20 + 8) if item[0] == 1]
            for block in blocks
            if block.kind == PACKET
        ]

        assert [frame.data for frame in after] == [
            b"first",
            b"xb-yb-zd",
            b"THIRD",
        ]
        assert [frame._replace(data=b"") for frame in after] == [
            frame._replace(data=b"") for frame in before
        ]
        assert comments == [[], [(1, b"why")], [(1, b"other")]]
        assert next(iterate_options(blocks[3], 28)) == (2, b"\1\0\0\0")
        assert derived.missed == ()
        assert derived.trace_id == compute_trace_id(after)
    assert not derived.path.exists()


def test_given_no_change_when_written_then_file_is_equal(source: Path) -> None:
    source.write_bytes(_build_trace("<", b"first", b"second"))

    with _write(source, []) as derived:
        assert derived.path.read_bytes() == source.read_bytes()


def test_given_bytes_not_in_frame_when_written_then_frame_stays(
    source: Path,
) -> None:
    source.write_bytes(_build_trace("<", b"first", b"second"))
    change = _change(1, b"second", b"SECOND")

    with _write(source, [change]) as derived:
        assert derived.missed == (change,)
        assert derived.path.read_bytes() == source.read_bytes()


@pytest.mark.parametrize(
    "change",
    [
        pytest.param(_change(9, b"first", b"FIRST"), id="no_such_frame"),
        pytest.param(_change(1, b"first", b"longer"), id="other_length"),
    ],
)
def test_given_change_that_does_not_fit_when_written_then_tool_error(
    change: FrameChange, source: Path
) -> None:
    source.write_bytes(_build_trace("<", b"first"))

    with (
        pytest.raises(ToolError),
        _write(source, [change]),
    ):
        pass
