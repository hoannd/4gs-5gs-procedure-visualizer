"""Test when the Index pass reads a trace again, and with which options."""

from collections.abc import Iterator, Sequence
from pathlib import Path
from tempfile import gettempdir
from typing import Any

import pytest

from psim_adapters.wireshark import tshark_pdu_reader
from psim_adapters.wireshark.tshark_pdu_reader import TsharkPDUReader
from psim_core.decoding.raw_pdu import FieldRequest
from psim_core.model.errors import ToolError
from psim_core.model.frame_lists import FrameLists
from psim_core.test.dissection_samples import RULES, build_field, build_layer

NO_LISTS = FrameLists(schema_version=1)
REQUEST = FieldRequest(by_protocol={"link": ("link.type",)})


def _build_row(number: int, layers: str, *types: str) -> dict[str, Any]:
    return {
        "frame.number": (str(number),),
        "frame.protocols": (layers,),
        "link.type": types,
    }


def _replace_tshark(
    monkeypatch: pytest.MonkeyPatch,
    rows: Sequence[dict[str, Any]],
    lost: Sequence[int] = (),
) -> list[tuple[set[int], Sequence[str]]]:
    """Answer in place of tshark, and return the calls for trees."""
    calls = []

    def read_trees(
        _trace: Path,
        frames: set[int],
        _profile: object,
        options: Sequence[str],
    ) -> Iterator[tuple[int, Any]]:
        calls.append((set(frames), options))
        for number in sorted(frames - set(lost)):
            layer = build_layer("link", build_field("link.type", "1"))
            yield number, (layer, layer)

    monkeypatch.setattr(
        tshark_pdu_reader, "read_field_rows", lambda *_, **__: iter(rows)
    )
    monkeypatch.setattr(tshark_pdu_reader, "read_trees", read_trees)
    return calls


def _read(reader: TsharkPDUReader) -> list[tuple[int, int]]:
    pdus = reader.read(Path("trace.pcapng"), REQUEST, Path(gettempdir()))
    return [(pdu.frame, pdu.sub) for pdu in pdus]


def test_given_simple_frames_when_read_then_trace_is_read_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _replace_tshark(monkeypatch, [_build_row(1, "eth:link", "1")])

    assert _read(TsharkPDUReader(RULES, NO_LISTS, {})) == [(1, 0)]
    assert calls == []


@pytest.mark.parametrize(
    ("layers", "options"),
    [
        (
            "eth:sctp:link",
            ["--disable-protocol=tcp", "--disable-protocol=udp"],
        ),
        ("eth:tcp:link", ["--disable-protocol=udp"]),
    ],
)
def test_given_unclear_frame_when_read_then_only_its_transports(
    monkeypatch: pytest.MonkeyPatch, layers: str, options: Sequence[str]
) -> None:
    rows = [
        _build_row(1, "eth:tcp:link", "1"),
        _build_row(2, layers, "1", "1"),
        _build_row(3, "eth:sctp:link", "1", "1"),
    ]
    calls = _replace_tshark(monkeypatch, rows)

    assert _read(TsharkPDUReader(RULES, NO_LISTS, {})) == [
        (1, 0),
        (2, 0),
        (2, 1),
        (3, 0),
        (3, 1),
    ]
    assert calls == [({2, 3}, ["-C", "psim", *options])]


def test_given_lost_tree_when_read_then_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = [_build_row(n, "eth:link", "1", "1") for n in (1, 2)]
    _replace_tshark(monkeypatch, rows, lost=[1])

    with pytest.raises(ToolError, match="lost a frame"):
        _read(TsharkPDUReader(RULES, NO_LISTS, {}))
