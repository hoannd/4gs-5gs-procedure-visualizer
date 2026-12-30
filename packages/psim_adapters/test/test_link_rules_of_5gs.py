"""The link rules in content/ for what no lab trace has (SAD C.6.5)."""

import re
from pathlib import Path

import pytest

from psim_adapters.input_files import read_decoding_rules, read_link_rules
from psim_core.correlation.ue_correlation import correlate_messages
from psim_core.model import MessageRecord
from psim_core.test.signalling_samples import build_message

CONTENT = Path(__file__).resolve().parents[3] / "content"
LINK_RULES = read_link_rules(CONTENT)
CREATE = "sbi.Npcf_SMPolicyControl_Create"
NOTIFY = "sbi.Npcf_SMPolicyControl_UpdateNotify"
ESTABLISH = "pfcp.SessionEstablishmentRequest"
FIRST = ("supi", "imsi-001010000000001")
SECOND = ("supi", "imsi-001010000000002")
ADDRESS = ("callback_uri", "192.0.2.4/notify/1")
UE_IP = ("ue_ip", "198.51.100.2")
TMSI = ("fiveg_tmsi", "77", "AMF")


def _build(
    frame: int, msg_type: str, *ids: tuple[str, ...], sub: int = 0
) -> MessageRecord:
    return build_message(
        frame,
        msg_type,
        at=frame,
        sub=sub,
        parent_sub=0 if sub else None,
        ids=[
            {"kind": kind, "value": value, "scope": scope[0] if scope else None}
            for kind, value, *scope in ids
        ],
    )


def _list_owners(*records: MessageRecord) -> list[str | None]:
    result = correlate_messages(records, LINK_RULES, "cr-111111111111")
    assert result.quality.correlation_conflicts == 0
    return [
        item.ue_id and item.ue_id.rpartition("-")[2] for item in result.timeline
    ]


def test_given_notification_when_correlated_then_ue_of_the_address() -> None:
    owners = _list_owners(
        _build(1, CREATE, FIRST, ADDRESS),
        _build(2, NOTIFY, ADDRESS),
        # The node gives the address again, for a session of another UE.
        _build(3, CREATE, SECOND, ADDRESS),
        _build(4, NOTIFY, ADDRESS),
    )

    assert owners == ["1", "1", "2", "2"]


def test_given_concealed_suci_when_correlated_then_n2_and_sbi_joined() -> None:
    suci = "suci-0-001-01-0000-1-7-0a1b2c3d4e"
    connection = ("ran_ue_ngap_id", "1", "gNB")

    owners = _list_owners(
        _build(1, "ngap.InitialUEMessage", connection),
        _build(1, "nas-5gs.RegistrationRequest", ("suci", suci), sub=1),
        _build(
            2,
            "sbi.Nausf_UEAuthentication_Authenticate",
            ("supi_or_suci", suci),
        ),
    )

    assert owners == ["1", "1", "1"]


def test_given_pfcp_session_when_correlated_then_ue_of_its_address() -> None:
    owners = _list_owners(
        _build(1, CREATE, FIRST, UE_IP),
        _build(2, ESTABLISH, UE_IP, ("fseid", "0x1", "192.0.2.4")),
        # Another data network can have the same address at the same time.
        _build(3, CREATE, SECOND, UE_IP),
        _build(4, ESTABLISH, UE_IP, ("fseid", "0x2", "192.0.2.4")),
    )

    assert owners == ["1", "1", "2", "2"]


def test_given_paging_and_return_when_correlated_then_ue_of_the_guti() -> None:
    owners = _list_owners(
        _build(1, "nas-5gs.RegistrationAccept", FIRST, TMSI),
        _build(2, "ngap.Paging", TMSI),
        _build(3, "ngap.InitialUEMessage", TMSI, ("ran_ue_ngap_id", "2", "g")),
        # The AMF gives the number to another UE.
        _build(4, "nas-5gs.RegistrationAccept", SECOND, TMSI),
        _build(5, "ngap.Paging", TMSI),
    )

    assert owners == ["1", "1", "1", "2", "2"]


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        ("imsi-001010000000001", "imsi-001010000000001"),
        ("msisdn-123; imsi-001010000000001", "imsi-001010000000001"),
        ("imsi-001010000000001 ; msisdn-123", "imsi-001010000000001"),
        ("msisdn-1234567890", None),
        # The address of a resource can have a SUPI in the middle.
        ("/nudm-sdm/v2/imsi-001010000000001/am-data", None),
    ],
)
def test_given_correlation_header_when_read_then_supi(
    header: str, expected: str | None
) -> None:
    (adapter,) = (
        item
        for item in read_decoding_rules(CONTENT).adapters
        if item.adapter == "sbi"
    )
    (source,) = (
        item
        for item in adapter.list_sources("supi")
        if item.field == "http2.header.value"
    )
    assert source.pattern is not None

    found = re.search(source.pattern, header)

    assert (found and found[1]) == expected


def test_given_end_marker_when_correlated_then_ue_of_its_tunnel() -> None:
    tunnel = ("0x00000051", "192.0.2.31")

    owners = _list_owners(
        _build(
            1,
            "ngap.PDUSessionResourceSetupResponse",
            ("ran_ue_ngap_id", "1", "gNB"),
            ("n3_teid", *tunnel),
        ),
        _build(2, "gtp.EndMarker", ("teid", *tunnel)),
        # Another node can give the same number.
        _build(3, "gtp.EndMarker", ("teid", tunnel[0], "192.0.2.32")),
    )

    assert owners[:2] == ["1", "1"]
    assert owners[2] != "1"
