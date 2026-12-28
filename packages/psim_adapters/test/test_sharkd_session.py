"""Test the Detail pass with a small program in the place of sharkd."""

import sys
from pathlib import Path

import pytest

from psim_adapters.wireshark.sharkd_frame_reader import SharkdFrameReader
from psim_core.model.errors import ToolError
from psim_core.model.message_detail import (
    DataSourceKind,
    NodeKind,
    NodeQuality,
)

# Frame 2 always stops the program, and frame 3 only the first time.
PROGRAM = """
import json, pathlib, sys, time
mark = pathlib.Path(sys.argv[1])
for line in sys.stdin:
    request = json.loads(line)
    number = request["params"].get("frame")
    if number == 2:
        sys.exit(1)
    if number == 3 and not mark.exists():
        mark.touch()
        time.sleep(60)
    answer = {"id": request["id"], "result": {
        "bytes": "AAEC",
        "ds": [{"name": "Reassembled SCTP (2 bytes)", "bytes": "AwQ="}],
        "tree": [{"l": "Layer", "fn": "layer", "f": "layer", "t": "proto",
                  "h": [0, 3], "n": [
            {"l": "ID: 5", "fn": "layer.id", "f": "layer.id == 5",
             "h": [1, 1], "ds": 1},
            {"l": "Text", "fn": "text", "f": "frame[0:1] == 00", "g": True,
             "n": [{"l": "Expert", "fn": "_ws.expert", "f": "_ws.expert",
                    "t": "proto", "g": True, "n": [
                {"l": "Group", "fn": "_ws.expert.group",
                 "f": '_ws.expert.group == "Undecoded"', "g": True}]}]}]}]}}
    if number == 4:
        answer = {"id": request["id"], "error": {"message": "no frame"}}
    print(json.dumps(answer), flush=True)
"""


@pytest.fixture
def reader(tmp_path: Path) -> SharkdFrameReader:
    command = (sys.executable, "-c", PROGRAM, str(tmp_path / "mark"))
    return SharkdFrameReader({}, request_seconds=5, command=command)


def test_given_answer_when_read_then_nodes_and_sources(
    reader: SharkdFrameReader,
) -> None:
    (frame,) = reader.read(Path("trace"), [1, 1])

    (layer,) = frame.layers
    field, text = layer.children
    assert layer.kind is NodeKind.PROTO
    assert (field.value, field.source, field.offset) == ("5", 1, 1)
    assert (text.field, text.kind) == ("", NodeKind.GENERATED)
    assert text.quality is NodeQuality.UNKNOWN
    assert text.children[0].kind is NodeKind.EXPERT
    assert [(s.id, s.kind, s.data) for s in frame.sources] == [
        (0, DataSourceKind.FRAME, b"\0\1\2"),
        (1, DataSourceKind.REASSEMBLED, b"\3\4"),
    ]


def test_given_failures_when_read_then_other_frames_have_an_answer(
    reader: SharkdFrameReader,
) -> None:
    frames = {
        frame.number: frame.error
        for frame in reader.read(Path("trace"), [4, 5, 3, 2, 1])
    }

    # The second try reads frame 3.
    assert list(frames) == [1, 2, 3, 4, 5]
    assert [number for number, error in frames.items() if error] == [2, 4]
    assert frames[4] == "sharkd refused frame: no frame"


def test_given_missing_program_when_read_then_image_is_named() -> None:
    reader = SharkdFrameReader({}, command=("psim-missing-program",))

    with pytest.raises(ToolError, match="image of the worker"):
        list(reader.read(Path("trace"), [1]))
