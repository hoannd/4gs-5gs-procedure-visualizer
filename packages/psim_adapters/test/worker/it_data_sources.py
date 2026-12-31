"""The blocks of a message whose bytes came in several frames (E.4.4)."""

import json
from pathlib import Path

import pytest

from psim_adapters.input_files import read_input_file
from psim_adapters.test.capture_files import (
    build_ngap_downlink,
    build_ngap_fragments,
    build_ngap_frame,
    build_pcap,
    build_security_mode_command,
    split_ipv4,
)
from psim_adapters.test.worker.golden_traces import ROOT, TRACE_5G
from psim_adapters.wireshark.profile import WiresharkProfile
from psim_adapters.wireshark.sharkd_frame_reader import SharkdFrameReader
from psim_core.decoding.data_sources import add_fragments, list_text_bodies
from psim_core.decoding.message_tree import DissectedFrame, build_message_trees
from psim_core.model.dissection_rules import (
    DISSECTION_RULES_FILE,
    DissectionRules,
)

pytestmark = pytest.mark.integration

CONTENT = ROOT / "content"
RULES = read_input_file(CONTENT / DISSECTION_RULES_FILE, DissectionRules)
PROFILE = WiresharkProfile.load(CONTENT)
FILES = PROFILE.build_files(PROFILE.describe())
MESSAGE = build_ngap_downlink(1, build_security_mode_command(0, algorithms=0))


def _read(trace: Path, *frames: int) -> list[DissectedFrame]:
    return [
        add_fragments(frame, RULES.fragment_fields)
        for frame in SharkdFrameReader(FILES).read(trace, frames)
    ]


def test_given_message_in_two_chunks_when_read_then_both_frames_are_named(
    tmp_path: Path,
) -> None:
    trace = tmp_path / "chunks.pcap"
    trace.write_bytes(build_pcap(build_ngap_fragments(MESSAGE)))

    [frame] = _read(trace, 2)

    joined = frame.sources[1]
    first, second = joined.fragments or ()
    assert joined.data == MESSAGE
    assert (first.frame, second.frame) == (1, 2)
    assert first.offset + first.length == second.offset
    assert second.offset + second.length == len(MESSAGE)
    assert first.place is None
    assert second.place is not None
    start = second.place.offset
    own = frame.sources[second.place.source].data
    assert own[start : start + second.length] == MESSAGE[second.offset :]


def test_given_packet_in_pieces_when_read_then_each_frame_is_named(
    tmp_path: Path,
) -> None:
    trace = tmp_path / "pieces.pcap"
    pieces = split_ipv4(build_ngap_frame([MESSAGE]), 48)
    trace.write_bytes(build_pcap(pieces))

    [frame] = _read(trace, len(pieces))

    fragments = frame.sources[1].fragments or ()
    assert [part.frame for part in fragments] == [*range(1, len(pieces) + 1)]
    assert [part.place is None for part in fragments] == [
        *[True] * (len(pieces) - 1),
        False,
    ]


def test_given_lab_trace_when_read_then_each_body_is_a_json_text() -> None:
    count = 0
    for frame in _read(TRACE_5G, *range(600, 760)):
        for message in build_message_trees(frame, RULES):
            for body in list_text_bodies(message.tree, RULES.text_bodies):
                data = message.sources[body.source].data
                text = data[body.offset : body.offset + body.length]
                assert isinstance(json.loads(text), (dict, list))
                count += 1
    assert count > 0
