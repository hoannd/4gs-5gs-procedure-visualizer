"""Compare the Index pass and the Detail pass with the lab traces.

The checklists are drafts until a person confirms them (`status`).
"""

import struct
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import replace
from pathlib import Path
from tempfile import gettempdir
from typing import Any

import pytest

from psim_adapters.input_files import read_input_file
from psim_adapters.pipeline_factory import read_decoding_setup
from psim_adapters.test.capture_files import (
    build_ipv4,
    build_pcap,
    build_udp,
)
from psim_adapters.test.worker.golden_traces import (
    ROOT,
    TRACE_4G,
    TRACE_5G,
    load_checklist,
)
from psim_adapters.wireshark.listed_frames import NUMBER_FIELD
from psim_adapters.wireshark.pdml_reader import read_trees
from psim_adapters.wireshark.profile import WiresharkProfile
from psim_adapters.wireshark.programs import (
    PROFILE_NAME,
    open_program,
    run_program,
)
from psim_adapters.wireshark.sharkd_frame_reader import SharkdFrameReader
from psim_adapters.wireshark.simple_frames import (
    has_layer,
    list_fields,
    read_simple_frame,
)
from psim_adapters.wireshark.tshark_fields import read_field_rows
from psim_adapters.wireshark.tshark_message_records_adapter import (
    build_field_request,
)
from psim_adapters.wireshark.tshark_pdu_reader import TsharkPDUReader
from psim_core.decoding.dissection_tree import CIPHERED_LABEL, split_frame
from psim_core.decoding.message_tree import MessageTree, build_message_trees
from psim_core.decoding.raw_pdu import FieldRequest, RawPDU, build_raw_pdu
from psim_core.model.dissection_rules import (
    DISSECTION_RULES_FILE,
    DissectionRules,
)
from psim_core.model.errors import InputDataError, ToolError
from psim_core.model.frame_lists import FRAME_LISTS_FILE, FrameLists
from psim_core.model.message_detail import DetailNode
from psim_core.model.vocabulary import DecodeQuality

pytestmark = pytest.mark.integration

CONTENT = ROOT / "content"
RULES = read_input_file(CONTENT / DISSECTION_RULES_FILE, DissectionRules)
FRAME_LISTS = read_input_file(CONTENT / FRAME_LISTS_FILE, FrameLists)
PROFILE = WiresharkProfile.load(CONTENT)
FILES = PROFILE.build_files(PROFILE.describe())
CARRIER = (
    "frame.time_epoch",
    "ip.src",
    "ip.dst",
    "sctp.srcport",
    "sctp.data_tsn",
    "tcp.stream",
    "udp.srcport",
)
BOTH_TRACES = pytest.mark.parametrize("trace", [TRACE_4G, TRACE_5G])


def _build_request(checklist: Any = None) -> FieldRequest:
    """Ask for the message fields, and for those of the checklist."""
    wanted = {p.name: dict.fromkeys(p.message_fields) for p in RULES.protocols}
    for message in checklist["procedure"]["messages"] if checklist else ():
        for name in message["fields"]:
            protocol = name.partition(".")[0]
            # JSON is the body of HTTP/2.
            wanted[protocol if protocol in wanted else "http2"][name] = None
    return FieldRequest(
        CARRIER, {name: tuple(fields) for name, fields in wanted.items()}
    )


def _read_pdus(trace: Path, request: FieldRequest) -> list[RawPDU]:
    reader = TsharkPDUReader(RULES, FRAME_LISTS, FILES)
    return list(reader.read(trace, request, Path(gettempdir())))


def _read_messages(trace: Path, frames: Iterable[int]) -> list[MessageTree]:
    return [
        message
        for frame in SharkdFrameReader(FILES).read(trace, frames)
        for message in build_message_trees(frame, RULES)
    ]


def _list_fields(nodes: Iterable[DetailNode]) -> set[str]:
    return {
        name
        for node in nodes
        for name in ({node.field or ""} | _list_fields(node.children or ()))
    }


def _build_gtpv2(flags: int, kind: int, elements: bytes = b"") -> bytes:
    length = 8 + len(elements)
    return struct.pack(">BBHIBBBB", flags, kind, length, 1, 0, 0, 3, 0) + (
        elements
    )


def _write_gtpv2(path: Path, data: bytes) -> Path:
    packet = build_ipv4("192.0.2.1", "192.0.2.2", build_udp(2123, 2123, data))
    path.write_bytes(build_pcap([packet]))
    return path


@BOTH_TRACES
def test_given_lab_trace_when_read_then_pdus_fit_checklist(
    trace: Path,
) -> None:
    pdus = _read_pdus(trace, _build_request())

    # The checklist counts messages, so the values of `count_field`.
    for name, expected in load_checklist(trace)["protocols"].items():
        count_field = expected["count_field"]
        counts = Counter(
            p.frame
            for p in pdus
            if p.protocol == name and count_field in p.fields
        )
        assert all(len(p.fields.get(count_field, ())) <= 1 for p in pdus)
        assert (len(counts), counts.total()) == (
            expected["frames"],
            expected["pdus"],
        )
        assert {str(f): n for f, n in counts.items() if n > 1} == (
            expected["several"]
        )


@BOTH_TRACES
def test_given_lab_trace_when_read_then_fields_fit_checklist(
    trace: Path,
) -> None:
    checklist = load_checklist(trace)
    found: defaultdict[tuple[int, str], list[str]] = defaultdict(list)
    for pdu in _read_pdus(trace, _build_request(checklist)):
        for name, values in pdu.fields.items():
            found[pdu.frame, name] += values

    messages = checklist["procedure"]["messages"]
    assert messages
    for message in messages:
        assert {
            name: found[message["frame"], name] for name in message["fields"]
        } == message["fields"], message["step"]


@BOTH_TRACES
def test_given_lab_trace_when_both_passes_run_then_same_pdus(
    trace: Path,
) -> None:
    checklist = load_checklist(trace)
    request = _build_request(checklist)
    frames = range(1, checklist["frames"] + 1)

    pdus = _read_pdus(trace, request)
    messages = _read_messages(trace, frames)
    from_trees = []
    places = []
    for number, layers in read_trees(trace, frames, profile=FILES):
        for pdu in split_frame(layers, RULES):
            from_trees.append(build_raw_pdu(number, pdu, request))
            places.append((pdu.root.offset, pdu.root.length))

    # The quick way through the fields gives what the tree gives.
    assert pdus == from_trees
    assert [(m.frame, m.sub, m.parent_sub, m.protocol) for m in messages] == [
        (p.frame, p.sub, p.parent_sub, p.protocol) for p in pdus
    ]
    assert [m.is_ciphered for m in messages] == [p.is_ciphered for p in pdus]
    assert [(m.pdu.offset, m.pdu.length) for m in messages] == places


@pytest.mark.parametrize(
    "name", ["lab/5g/3a", "lab/5g/5a", "long/5g/nas-ciphered", "long/5g/one-ue"]
)
def test_given_fields_of_adapters_when_read_then_http2_needs_no_tree(
    name: str,
) -> None:
    (trace,) = (ROOT / "test/golden" / name).glob("*.pcapng")
    request = build_field_request(read_decoding_setup(CONTENT))
    options = ("-C", PROFILE_NAME)
    names = list_fields(RULES, request, FRAME_LISTS)
    found = {
        int(row[NUMBER_FIELD][0]): (row, pdus)
        for row in read_field_rows(trace, names, options, profile=FILES)
        if (pdus := read_simple_frame(row, RULES, request, FRAME_LISTS)) != ()
    }

    assert all(p for row, p in found.values() if has_layer(row, "http2"))
    clear = {number: pdus for number, (_, pdus) in found.items() if pdus}
    several = 0
    for number, layers in read_trees(trace, clear, FILES):
        expected = [
            build_raw_pdu(number, pdu, request)
            for pdu in split_frame(layers, RULES)
        ]
        assert _join_bytes(clear[number]) == _join_bytes(expected)
        several += len(expected) > 1
    assert several > 100


def _join_bytes(pdus: Iterable[RawPDU]) -> list[RawPDU]:
    """Remove the colons that only the tree has in a field of bytes."""
    return [
        replace(
            pdu,
            fields={
                name: tuple(v.replace(":", "") for v in values)
                for name, values in pdu.fields.items()
            },
        )
        for pdu in pdus
    ]


@BOTH_TRACES
def test_given_checklist_message_when_detail_read_then_tree_has_fields(
    trace: Path,
) -> None:
    for expected in load_checklist(trace)["procedure"]["messages"]:
        messages = _read_messages(trace, [expected["frame"]])

        fields = _list_fields(node for m in messages for node in m.tree)
        assert set(expected["fields"]) <= fields, expected["step"]
        assert {m.decode_quality for m in messages} == {DecodeQuality.FULL}


def test_given_ciphered_nas_when_read_then_no_field_of_a_guess() -> None:
    pdus = [
        pdu
        for pdu in _read_pdus(TRACE_5G, _build_request())
        if pdu.protocol == "nas-5gs"
    ]
    ciphered = {(p.frame, p.sub): p for p in pdus if p.is_ciphered}

    # Six of them, as the Probe report says.
    assert len(ciphered) == 6
    assert all(not pdu.fields for pdu in ciphered.values())
    for message in _read_messages(TRACE_5G, [key[0] for key in ciphered]):
        if (message.frame, message.sub) in ciphered:
            assert message.tree[0].children is not None
            assert message.tree[0].children[-1].label == CIPHERED_LABEL


def test_given_two_messages_in_one_datagram_when_read_then_two_pdus(
    tmp_path: Path,
) -> None:
    # The first message has the piggybacking flag.
    data = _build_gtpv2(0x58, 33) + _build_gtpv2(0x48, 95)
    trace = _write_gtpv2(tmp_path / "piggyback.pcap", data)

    pdus = _read_pdus(trace, _build_request())

    assert [(p.sub, p.parent_sub, p.fields) for p in pdus] == [
        (0, None, {"gtpv2.message_type": ("33",)}),
        (1, None, {"gtpv2.message_type": ("95",)}),
    ]
    assert [(m.sub, m.pdu.length) for m in _read_messages(trace, [1])] == [
        (0, 12),
        (1, 12),
    ]


@pytest.mark.parametrize(
    ("element", "is_malformed"),
    [
        # The dissector stops at an address that is not there.
        pytest.param(b"\x57\x00\x01\x00\x86", True, id="cut_address"),
        # The dissector goes on, and says that the length is an error.
        pytest.param(b"\x02\x00\x40\x00\x10", True, id="wrong_length"),
        pytest.param(b"\xfd\x00\x02\x00ab", False, id="unknown_element"),
    ],
)
def test_given_wrong_element_when_read_then_partial(
    element: bytes,
    is_malformed: bool,  # noqa: FBT001 - a value of the table above
    tmp_path: Path,
) -> None:
    trace = _write_gtpv2(
        tmp_path / "wrong.pcap", _build_gtpv2(0x48, 33, element)
    )

    (pdu,) = _read_pdus(trace, _build_request())
    (message,) = _read_messages(trace, [1])

    assert pdu.is_malformed is is_malformed
    assert pdu.decode_quality is DecodeQuality.PARTIAL
    assert message.decode_quality is DecodeQuality.PARTIAL


def test_given_profile_when_loaded_then_each_preference_is_set() -> None:
    command = ("tshark", "-C", "psim", "-G", "currentprefs")
    with open_program(command, profile=FILES) as lines:
        # A line with # shows a value that is the default.
        pairs = [line.lstrip("#").partition(": ") for line in lines]
    current = {name: value.strip() for name, _, value in pairs}

    for name, value in PROFILE.list_preferences().items():
        assert current[name].casefold() == value.casefold(), name


def test_given_decode_as_rule_when_read_then_both_programs_use_it(
    tmp_path: Path,
) -> None:
    # Some connections of this part have no start, and only the port tells
    # Wireshark that they carry HTTP/2.
    trace = tmp_path / "late.pcapng"
    run_program(["editcap", "-r", str(TRACE_5G), str(trace), "500-867"])
    empty = WiresharkProfile({**PROFILE.files, "decode_as_entries": b""})
    counts = []

    for rules in ([], ["tcp.port==7777,http2"]):
        files = empty.build_files(empty.describe(rules))
        pdus = TsharkPDUReader(RULES, FRAME_LISTS, files).read(
            trace, _build_request(), tmp_path
        )
        frames = SharkdFrameReader(files).read(trace, range(1, 369))
        found = [p.protocol for p in pdus].count("http2")
        messages = [
            m.protocol
            for frame in frames
            for m in build_message_trees(frame, RULES)
        ]
        assert messages.count("http2") == found
        counts.append(found)

    assert counts[0] < counts[1]


def test_given_unknown_protocol_in_rule_when_built_then_refused() -> None:
    with pytest.raises(InputDataError, match="does not know the protocol"):
        PROFILE.build_files(PROFILE.describe(["tcp.port==1,nosuch"]))


def test_given_unknown_field_when_read_then_tool_error() -> None:
    request = FieldRequest(("frame.no_such_field",))

    with pytest.raises(ToolError, match="no_such_field"):
        _read_pdus(TRACE_4G, request)
