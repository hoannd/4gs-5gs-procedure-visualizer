"""Read messages that the trace has twice, and elements without a name.

No lab trace has two capture points or an element that Wireshark cannot
name. So the packets are made here. pycrate 0.8.1 encoded the resets.
"""

import struct
from collections.abc import Sequence
from itertools import pairwise
from pathlib import Path

import pytest

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.pipeline_factory import read_decoding_setup
from psim_adapters.test.capture_files import (
    SCTP,
    TCP,
    build_ipv4,
    build_ngap_downlink,
    build_ngap_fragments,
    build_ngap_frame,
    build_pcapng,
    build_sctp,
    build_tcp,
    build_udp,
)
from psim_adapters.test.worker.golden_traces import ROOT
from psim_adapters.wireshark.part_decoding import (
    DecodingProcesses,
    RecordSource,
    decode_trace,
)
from psim_adapters.wireshark.programs import open_program
from psim_adapters.wireshark.trace_lanes import PartSizes
from psim_adapters.wireshark.tshark_message_records_adapter import (
    build_field_request,
)
from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.message_record import MessageFlag
from psim_core.model.vocabulary import DecodeQuality
from psim_core.test.pipeline_samples import NAS_NOTES, PLAIN_MANIFEST

pytestmark = pytest.mark.integration

A, B = "192.0.2.1", "192.0.2.2"
SETUP = read_decoding_setup(ROOT / "content")
SOURCE = RecordSource(
    SETUP.rules,
    TopologyMap.from_document(
        {
            "schema_version": 1,
            "trace": PLAIN_MANIFEST.inputs.trace_id,
            "nodes": [{"name": "MME", "type": "mme", "addresses": [A]}],
        }
    ),
    dict(SETUP.profile.files),
    build_field_request(SETUP),
    NAS_NOTES,
)
WHOLE = PartSizes()
PARTS = PartSizes(undivided_frames=0, range_frames=3, connection_bytes=100)
S1AP = (36412, 18)
DIAMETER = (3868, 46)
NAS = bytes.fromhex("7e0056000200002100000000000000000000000000000000")
DOWNLINK = build_ngap_downlink(1, NAS)

HTTP2_START = b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n" + bytes.fromhex(
    "000000040000000000"
)


def _build_http2(kind: int, flags: int, data: bytes) -> bytes:
    head = struct.pack(">I", len(data))[1:] + bytes([kind, flags])
    return head + struct.pack(">I", 1) + data


# The method POST, the scheme http and the path `/`, without the END_STREAM
# flag. Then a body with it.
HEAD = _build_http2(1, 4, bytes([0x83, 0x86, 0x84]))
BODY = _build_http2(0, 1, b"abc")


def _build_gtpv2(elements: bytes = b"", number: int = 5) -> bytes:
    """Build an Echo Request."""
    rest = number.to_bytes(3) + b"\x00" + elements
    data = struct.pack(">BBH", 0x40, 1, len(rest)) + rest
    return build_ipv4(A, B, build_udp(2123, 2123, data))


def _build_pfcp(elements: bytes) -> bytes:
    """Build a Heartbeat Request with its Recovery Time Stamp."""
    rest = bytes.fromhex("000001000060000400000001") + elements
    data = struct.pack(">BBH", 0x20, 1, len(rest)) + rest
    return build_ipv4(A, B, build_udp(8805, 8805, data))


def _build_diameter(elements: bytes) -> bytes:
    """Build an Update Location Request without its mandatory elements."""
    head = b"\x01" + (20 + len(elements)).to_bytes(3)
    head += b"\xc0" + (316).to_bytes(3) + struct.pack(">III", 16777251, 1, 2)
    payload = build_sctp(*DIAMETER, head + elements, tsn=1)
    return build_ipv4(A, B, payload, SCTP)


def _build_ngap(elements: bytes) -> bytes:
    """Build a Downlink NAS Transport with one more element."""
    message = bytearray(DOWNLINK)
    message[3] += len(elements)
    message[6] += 1
    return build_ngap_frame([bytes(message) + elements])


def _build_s1ap(data: str) -> bytes:
    payload = build_sctp(*S1AP, bytes.fromhex(data), tsn=1)
    return build_ipv4(A, B, payload, SCTP)


def _build_segment(sequence: int, data: bytes) -> bytes:
    return build_ipv4(A, B, build_tcp(4000, 7777, sequence, data), TCP)


def _decode(
    directory: Path,
    packets: Sequence[bytes],
    points: Sequence[int] | None = None,
    times_us: Sequence[int] | None = None,
    sizes: PartSizes = WHOLE,
) -> dict[str, MessageRecord]:
    trace = directory / "trace.pcapng"
    trace.write_bytes(build_pcapng(packets, points=points, times_us=times_us))
    processes = DecodingProcesses(2, TemporaryArea(directory / "temporary"))
    records = {
        record.key: record
        for record in decode_trace(SOURCE, trace, processes, sizes)
    }
    return dict(
        sorted(records.items(), key=lambda item: (item[1].frame, item[1].sub))
    )


def _decode_one(directory: Path, packet: bytes) -> MessageRecord:
    return _decode(directory, [packet])["1.0"]


@pytest.mark.parametrize("sizes", [WHOLE, PARTS], ids=["whole", "parts"])
def test_given_two_capture_points_when_decoded_then_original_and_copy(
    sizes: PartSizes, tmp_path: Path
) -> None:
    first = HTTP2_START + HEAD
    packets = [
        build_ngap_frame([DOWNLINK]),
        *build_ngap_fragments(DOWNLINK, tsn=2),
        _build_gtpv2(),
        _build_segment(1, first),
        _build_segment(1 + len(first), BODY),
    ]
    # Each packet comes to the second point 100 microseconds later.
    records = _decode(
        tmp_path,
        [packet for packet in packets for _ in range(2)],
        [0, 1] * len(packets),
        [
            second * 10**6 + late
            for second in range(1, len(packets) + 1)
            for late in (0, 100)
        ],
        sizes,
    )

    copies = {key: r.dup_of for key, r in records.items() if r.dup_of}
    assert copies == {
        "2.0": "1.0",
        "2.1": "1.1",
        # The message ends in the second fragment.
        "6.0": "5.0",
        "6.1": "5.1",
        "8.0": "7.0",
        # The first two frames of HTTP/2 in this packet are its start.
        "10.1": "9.1",
    }
    assert records.keys() == {*copies, *copies.values()}
    for key, original_key in copies.items():
        copy, original = records[key], records[original_key]
        assert (original.capture_point, copy.capture_point) == (0, 1)
        assert copy.ts == original.ts + 100_000
        assert copy.parent_sub == original.parent_sub
        assert (copy.msg_type, copy.ids, copy.txn, copy.len) == (
            original.msg_type,
            original.ids,
            original.txn,
            original.len,
        )
    assert (records["9.1"].body_frame, records["10.1"].body_frame) == (11, 12)


def test_given_request_sent_again_when_decoded_then_first_is_named(
    tmp_path: Path,
) -> None:
    packets = [_build_gtpv2(), _build_gtpv2(number=6), _build_gtpv2()]

    records = _decode(tmp_path, packets)

    assert [(r.dup_of, r.retrans_of) for r in records.values()] == [
        (None, None),
        (None, None),
        (None, "1.0"),
    ]


@pytest.mark.parametrize(
    ("packet", "length"),
    [
        (build_ngap_frame([DOWNLINK]), len(DOWNLINK)),
        (_build_gtpv2(), 8),
        # The element says how long it is, so the frame needs its tree.
        (_build_gtpv2(bytes.fromhex("fa000300010203")), 15),
    ],
    ids=["ngap", "gtpv2", "from_tree"],
)
def test_given_message_when_decoded_then_length_is_that_of_its_bytes(
    packet: bytes, length: int, tmp_path: Path
) -> None:
    assert _decode_one(tmp_path, packet).len == length


@pytest.mark.parametrize(
    ("data", "flags"),
    [
        (HEAD + BODY, ()),
        # The capture ended before the body did.
        (HEAD, (MessageFlag.UNREASSEMBLED,)),
    ],
)
def test_given_message_in_parts_when_decoded_then_length_and_end(
    data: bytes, flags: tuple[MessageFlag, ...], tmp_path: Path
) -> None:
    (record,) = _decode(
        tmp_path, [_build_segment(1, HTTP2_START + data)]
    ).values()

    assert record.len == len(data)
    assert record.flags == flags


CONNECTIONS_4G = [
    ("mme_ue_s1ap_id", "7"),
    ("mme_ue_s1ap_id", "8"),
    ("enb_ue_s1ap_id", "3"),
    ("enb_ue_s1ap_id", "4"),
]
CONNECTIONS_5G = [
    ("amf_ue_ngap_id", "10"),
    ("amf_ue_ngap_id", "11"),
    ("ran_ue_ngap_id", "2"),
    ("ran_ue_ngap_id", "3"),
]


@pytest.mark.parametrize(
    ("packet", "msg_type", "ids"),
    [
        (
            _build_s1ap(
                "000e001e0000020002400143005c00124001005b000460070003005b0004"
                "60080004"
            ),
            "s1ap.Reset",
            CONNECTIONS_4G,
        ),
        (
            _build_s1ap(
                "200e0018000001005d401101005b400460070003005b400460080004"
            ),
            "s1ap.ResetAcknowledge",
            CONNECTIONS_4G,
        ),
        # All connections of the interface, without a list.
        (
            _build_s1ap("000e000d0000020002400143005c000100"),
            "s1ap.Reset",
            [],
        ),
        (
            build_ngap_frame(
                [
                    bytes.fromhex(
                        "00140016000002000f4001860058000a4002600a0002600b0003"
                    )
                ]
            ),
            "ngap.NGReset",
            CONNECTIONS_5G,
        ),
        (
            build_ngap_frame(
                [bytes.fromhex("20140010000001006f400902600a0002600b0003")]
            ),
            "ngap.NGResetAcknowledge",
            CONNECTIONS_5G,
        ),
    ],
)
def test_given_reset_when_decoded_then_numbers_of_all_ues_and_flag(
    packet: bytes, msg_type: str, ids: list[tuple[str, str]], tmp_path: Path
) -> None:
    record = _decode_one(tmp_path, packet)

    assert record.msg_type == msg_type
    assert record.flags == (MessageFlag.MULTI_UE,)
    assert sorted((i.kind, i.value) for i in record.ids) == sorted(ids)


UNKNOWN_NGAP = struct.pack(">HBB", 5000, 0x40, 3) + b"\x01\x02\x03"
UNKNOWN_AVP = struct.pack(">IB", 99_999, 0x40) + (12).to_bytes(3) + b"abcd"
ORIGIN_HOST = struct.pack(">IB", 264, 0x40) + (12).to_bytes(3) + b"mme1"


@pytest.mark.parametrize(
    ("packet", "key"),
    [
        pytest.param(_build_ngap(UNKNOWN_NGAP), "1.0", id="ngap"),
        pytest.param(
            _build_s1ap("000e00140000030002400143005c000100" + "138840020102"),
            "1.0",
            id="s1ap",
        ),
        pytest.param(
            build_ngap_frame(
                [build_ngap_downlink(1, NAS + bytes.fromhex("5b0201020a"))]
            ),
            "1.1",
            id="nas-5gs",
        ),
        pytest.param(
            _build_gtpv2(bytes.fromhex("fa000300010203")), "1.0", id="gtpv2"
        ),
        pytest.param(
            _build_pfcp(struct.pack(">HH", 1999, 4) + b"abcd"),
            "1.0",
            id="pfcp",
        ),
        pytest.param(
            _build_diameter(ORIGIN_HOST + UNKNOWN_AVP), "1.0", id="diameter"
        ),
    ],
)
def test_given_element_without_name_when_decoded_then_flag_and_partial(
    packet: bytes, key: str, tmp_path: Path
) -> None:
    records = _decode(tmp_path, [packet])

    marked = [
        k for k, r in records.items() if MessageFlag.UNKNOWN_IE in r.flags
    ]
    assert marked == [key]
    assert records[key].decode_quality is DecodeQuality.PARTIAL


@pytest.mark.parametrize(
    "packet",
    [
        build_ngap_frame([DOWNLINK]),
        _build_gtpv2(bytes.fromhex("0300010005")),
        _build_pfcp(b""),
        _build_diameter(ORIGIN_HOST),
    ],
    ids=["ngap", "gtpv2", "pfcp", "diameter"],
)
def test_given_known_elements_when_decoded_then_no_flag(
    packet: bytes, tmp_path: Path
) -> None:
    for record in _decode(tmp_path, [packet]).values():
        assert record.flags == ()
        assert record.decode_quality is DecodeQuality.FULL


def test_given_last_number_in_rules_when_compared_then_tshark_agrees() -> None:
    wanted = {
        protocol.unknown.numbers.field: protocol.unknown.numbers.last
        for protocol in SETUP.rules.dissection.protocols
        if protocol.unknown is not None and protocol.unknown.numbers is not None
    }
    found: dict[str, set[int]] = {name: set() for name in wanted}

    with open_program(["tshark", "-G", "values"]) as lines:
        for line in lines:
            columns = line.split("\t")
            if columns[0] == "V" and columns[1] in found:
                found[columns[1]].add(int(columns[2], 0))

    for name, last in wanted.items():
        numbers = sorted(found[name])
        assert (numbers[0], numbers[-1]) == (0, last)
        assert all(b == a + 1 for a, b in pairwise(numbers))
