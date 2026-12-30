"""Read the messages of a handover and a change of MME that no trace has.

`mobility_messages.yaml` has their bytes. The lab traces 4g/6a and 4g/8a have
the messages of a handover on S1, and `make test-golden` reads them.
"""

from collections.abc import Mapping
from pathlib import Path
from tempfile import gettempdir
from typing import Any

import pytest
from ruamel.yaml import YAML

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.pipeline_factory import read_decoding_setup
from psim_adapters.test.capture_files import (
    SCTP,
    UDP,
    build_ipv4,
    build_pcapng,
    build_sctp,
    build_udp,
)
from psim_adapters.test.worker.golden_traces import ROOT
from psim_adapters.wireshark.part_decoding import (
    DecodingProcesses,
    RecordSource,
    decode_trace,
)
from psim_adapters.wireshark.profile import WiresharkProfile
from psim_adapters.wireshark.trace_lanes import PartSizes
from psim_adapters.wireshark.tshark_message_records_adapter import (
    build_field_request,
)
from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.vocabulary import DecodeQuality
from psim_core.test.pipeline_samples import NAS_NOTES

pytestmark = pytest.mark.integration

SETUP = read_decoding_setup(ROOT / "content")
PROFILE = WiresharkProfile.load(ROOT / "content")
FILES = PROFILE.build_files(PROFILE.describe())
MESSAGES = YAML(typ="safe").load(
    Path(__file__)
    .with_name("mobility_messages.yaml")
    .read_text(encoding="utf-8")
)["messages"]
# Each node has one type and one address.
NODES = {
    "MME": ("mme", "192.0.2.1"),
    "MME 2": ("mme", "192.0.2.2"),
    "AMF": ("amf", "192.0.2.3"),
    "eNB": ("enb", "192.0.2.11"),
    "eNB 2": ("enb", "192.0.2.12"),
    "S-GW": ("sgw", "192.0.2.21"),
    "gNB": ("gnb", "192.0.2.31"),
    "gNB 2": ("gnb", "192.0.2.32"),
    "UPF": ("upf", "192.0.2.41"),
}
# Port and payload protocol ID of SCTP, or port of UDP.
SCTP_PORTS = {"s1ap": (36412, 18), "ngap": (38412, 60)}
UDP_PORTS = {"gtpv2": 2123, "gtp": 2152}
INTERFACES = {"s1ap": "S1-MME", "ngap": "N2", "gtpv2": "S10"}
IMSI = ("imsi", "001010000000001", None, None)


def _build_packet(number: int, message: Mapping[str, Any]) -> bytes:
    data = bytes.fromhex(message["data"])
    protocol = message["type"].partition(".")[0]
    ends = (NODES[message["from"]][1], NODES[message["to"]][1])
    if protocol in SCTP_PORTS:
        port, protocol_id = SCTP_PORTS[protocol]
        payload = build_sctp(port, protocol_id, data, tsn=number)
        return build_ipv4(*ends, payload, SCTP)
    port = UDP_PORTS[protocol]
    return build_ipv4(*ends, build_udp(port, port, data), UDP)


@pytest.fixture(scope="module")
def records(
    tmp_path_factory: pytest.TempPathFactory,
) -> dict[str, MessageRecord]:
    trace = tmp_path_factory.mktemp("trace") / "mobility.pcapng"
    trace.write_bytes(
        build_pcapng(
            [_build_packet(n, item) for n, item in enumerate(MESSAGES, 1)]
        )
    )
    topology = TopologyMap.from_document(
        {
            "schema_version": 1,
            "trace": f"sha256:{'0' * 64}",
            "nodes": [
                {"name": name, "type": kind, "addresses": [address]}
                for name, (kind, address) in NODES.items()
            ],
        }
    )
    source = RecordSource(
        SETUP.rules, topology, FILES, build_field_request(SETUP), NAS_NOTES
    )
    processes = DecodingProcesses(
        1, TemporaryArea(Path(gettempdir(), "psim-test"))
    )
    return {
        record.key: record
        for record in decode_trace(source, trace, processes, PartSizes())
    }


def _find(
    records: Mapping[str, MessageRecord], msg_type: str
) -> list[MessageRecord]:
    return [r for r in records.values() if r.msg_type == msg_type]


def _list_ids(
    record: MessageRecord,
) -> list[tuple[str, str, str | None, str | None]]:
    return [(i.kind, i.value, i.role, i.scope) for i in record.ids]


def test_given_each_message_when_read_then_name_and_ends_are_right(
    records: Mapping[str, MessageRecord],
) -> None:
    actual = [records[f"{number}.0"] for number in range(1, len(MESSAGES) + 1)]

    assert [(r.msg_type, r.src_node, r.dst_node) for r in actual] == [
        (item["type"], item["from"], item["to"]) for item in MESSAGES
    ]
    assert {
        (r.protocol, r.interface) for r in actual if r.protocol in INTERFACES
    } == {*INTERFACES.items()}
    assert not [
        r.key
        for r in records.values()
        if r.decode_quality is not DecodeQuality.FULL or r.flags
    ]


def test_given_forwarding_tunnels_when_read_then_each_teid_has_its_address(
    records: Mapping[str, MessageRecord],
) -> None:
    (acknowledge,) = _find(records, "s1ap.HandoverRequestAcknowledge")

    assert [i for i in _list_ids(acknowledge) if i[0] == "s1u_teid"] == [
        ("s1u_teid", "0x00000031", None, "192.0.2.12"),
        ("s1u_teid", "0x00000032", None, "192.0.2.12"),
        ("s1u_teid", "0x00000033", "forwarding_dl", "192.0.2.13"),
        ("s1u_teid", "0x00000034", "forwarding_ul", "192.0.2.14"),
    ]


@pytest.mark.parametrize(
    ("msg_type", "tunnels"),
    [
        ("ngap.HandoverRequest", [("0x00000041", "192.0.2.41")]),
        (
            "ngap.HandoverRequestAcknowledge",
            [("0x00000051", "192.0.2.32"), ("0x00000052", "192.0.2.32")],
        ),
        ("ngap.HandoverCommand", [("0x00000042", "192.0.2.41")]),
        ("ngap.PathSwitchRequest", [("0x00000051", "192.0.2.32")]),
        ("ngap.PathSwitchRequestAcknowledge", [("0x00000041", "192.0.2.41")]),
    ],
)
def test_given_handover_of_5gs_when_read_then_session_and_tunnels(
    records: Mapping[str, MessageRecord],
    msg_type: str,
    tunnels: list[tuple[str, str]],
) -> None:
    (record,) = _find(records, msg_type)

    ids = _list_ids(record)
    assert ("pdu_session_id", "5", None, None) in ids
    assert [(i[1], i[3]) for i in ids if i[0] == "n3_teid"] == tunnels


def test_given_handover_when_read_then_type_and_cause_have_names(
    records: Mapping[str, MessageRecord],
) -> None:
    (required,) = _find(records, "ngap.HandoverRequired")
    (failure,) = _find(records, "ngap.HandoverFailure")

    assert required.attrs["handover_type"] == "intra_5gs"
    assert required.cause == "radioNetwork:handover-desirable-for-radio-reason"
    assert required.cause_class is None
    assert (failure.cause, failure.cause_class) == (
        "radioNetwork:no-radio-resources-available-in-target-cell",
        "reject",
    )


@pytest.mark.parametrize(
    ("outer", "inner"),
    [
        (
            "gtpv2.IdentificationRequest",
            ["nas-eps.AttachRequest", "nas-eps.PDNConnectivityRequest"],
        ),
        ("gtpv2.ContextRequest", ["nas-eps.TrackingAreaUpdateRequest"]),
    ],
)
def test_given_nas_request_on_s10_when_read_then_a_message_between_the_mmes(
    records: Mapping[str, MessageRecord], outer: str, inner: list[str]
) -> None:
    (record,) = _find(records, outer)

    nested = [
        r for r in records.values() if r.frame == record.frame and r.sub > 0
    ]
    assert [r.msg_type for r in nested] == inner
    # The UE sent it on S1 before, so this copy is not on the interface NAS.
    assert {(r.src_node, r.dst_node, r.interface) for r in nested} == {
        ("MME 2", "MME", "S10")
    }


def test_given_change_of_mme_when_read_then_imsi_and_teid_of_s10(
    records: Mapping[str, MessageRecord],
) -> None:
    (identified,) = _find(records, "gtpv2.IdentificationResponse")
    (relocation,) = _find(records, "gtpv2.ForwardRelocationRequest")

    assert IMSI in _list_ids(identified)
    assert {
        IMSI,
        ("fteid", "0x00000062", "s10_mme", "192.0.2.1"),
        ("fteid", "0x00000073", "s11_sgw", "192.0.2.21"),
    } <= set(_list_ids(relocation))


def test_given_gtp_u_when_read_then_tunnel_of_the_node_that_gave_it(
    records: Mapping[str, MessageRecord],
) -> None:
    markers = _find(records, "gtp.EndMarker")
    (indication,) = _find(records, "gtp.ErrorIndication")

    assert [(r.interface, _list_ids(r)) for r in markers] == [
        ("S1-U", [("teid", "0x00000031", None, "192.0.2.11")]),
        ("N3", [("teid", "0x00000051", None, "192.0.2.31")]),
    ]
    # The sender does not know its own tunnel, which the header cannot name.
    assert _list_ids(indication) == [("teid", "0x00000031", None, "192.0.2.11")]
