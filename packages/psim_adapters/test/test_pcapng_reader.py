import struct
from pathlib import Path

import pytest

from psim_adapters.test.capture_files import build_block
from psim_adapters.wireshark.pcapng_reader import read_content, read_frames
from psim_core.model.errors import ToolError
from psim_core.model.identifiers import CapturedFrame


def _section(order: str) -> bytes:
    body = struct.pack(f"{order}IHHq", 0x1A2B3C4D, 1, 0, -1)
    return build_block(order, 0x0A0D0D0A, body)


def _interface(order: str, link_type: int = 1, options: bytes = b"") -> bytes:
    body = struct.pack(f"{order}HHI", link_type, 0, 0) + options
    return build_block(order, 1, body)


def _option(order: str, code: int, value: bytes) -> bytes:
    head = struct.pack(f"{order}HH", code, len(value))
    return head + value + bytes(-len(value) % 4)


def _packet(order: str, interface: int, units: int, data: bytes) -> bytes:
    head = struct.pack(
        f"{order}IIIII",
        interface,
        units >> 32,
        units & 0xFFFFFFFF,
        len(data),
        99,
    )
    return build_block(order, 6, head + data)


@pytest.fixture
def path(tmp_path: Path) -> Path:
    return tmp_path / "trace.pcapng"


@pytest.mark.parametrize("order", ["<", ">"])
def test_given_byte_order_when_read_then_frame_is_exact(
    order: str, path: Path
) -> None:
    path.write_bytes(
        _section(order)
        + _interface(order, link_type=101)
        + _packet(order, 0, 1796117400123456, b"abcde")
    )

    assert list(read_frames(path)) == [
        CapturedFrame(1796117400123456000, 0, 101, 99, b"abcde")
    ]


@pytest.mark.parametrize(
    ("options", "units", "ts_ns"),
    [
        pytest.param(b"", 7, 7000, id="microseconds"),
        pytest.param(_option("<", 9, b"\x09"), 7, 7, id="nanoseconds"),
        pytest.param(_option("<", 9, b"\x81"), 3, 1500000000, id="halves"),
        pytest.param(
            _option("<", 2, b"eth") + _option("<", 14, struct.pack("<q", 2)),
            7,
            2000007000,
            id="offset_after_name",
        ),
        pytest.param(
            _option("<", 0, b"") + _option("<", 9, b"\x09"),
            7,
            7000,
            id="end_of_options",
        ),
    ],
)
def test_given_time_options_when_read_then_nanoseconds(
    options: bytes, units: int, ts_ns: int, path: Path
) -> None:
    path.write_bytes(
        _section("<")
        + _interface("<", options=options)
        + _packet("<", 0, units, b"")
    )

    assert [frame.ts_ns for frame in read_frames(path)] == [ts_ns]


def test_given_two_sections_when_read_then_interfaces_keep_counting(
    path: Path,
) -> None:
    section = _section("<") + _interface("<") + _packet("<", 0, 1, b"x")
    path.write_bytes(section * 2)

    assert [frame.interface_id for frame in read_frames(path)] == [0, 1]
    assert read_content(path) == (2, False)


def test_given_block_with_keys_when_read_then_reported(path: Path) -> None:
    path.write_bytes(_section("<") + build_block("<", 10, b"secrets"))

    assert read_content(path).has_secrets


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(b"not a capture file", id="other_file"),
        pytest.param(_interface("<"), id="no_section"),
        pytest.param(_section("<")[:-1], id="cut_block"),
        pytest.param(_section("<") + b"\x01", id="cut_head"),
        pytest.param(_section("<") + _packet("<", 0, 1, b"x"), id="no_iface"),
        pytest.param(_section("<") + build_block("<", 3, b""), id="no_time"),
    ],
)
def test_given_damaged_file_when_read_then_tool_error(
    data: bytes, path: Path
) -> None:
    path.write_bytes(data)

    with pytest.raises(ToolError):
        list(read_frames(path))
