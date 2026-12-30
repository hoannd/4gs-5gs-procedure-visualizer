"""The link rules in content/ for a UE that moves (SAD C.6.4).

The lab has no trace with two MMEs or two AMFs, so these messages are made
here, with the identifiers that the protocol adapters give.
"""

from pathlib import Path

import pytest

from psim_adapters.input_files import read_link_rules
from psim_core.correlation.ue_correlation import correlate_messages
from psim_core.model import MessageRecord
from psim_core.model.message_record import MessageFlag
from psim_core.test.signalling_samples import build_message

CONTENT = Path(__file__).resolve().parents[3] / "content"
LINK_RULES = read_link_rules(CONTENT)

IMSI = ("imsi", "001010000000001")
GUTI = ("guti", "00101-2-1-77")
NEW_GUTI = ("guti", "00101-2-2-5")
SGW_TUNNEL = ("s1u_teid", "0x00000010", "192.0.2.20")
FIVEG_GUTI = ("fiveg_guti", "00101-2-1-0-77")
CONTEXT_ID = ("ue_context_id", "5g-guti-0010102004000000004d")
SUPI = ("supi", "imsi-001010000000001")
OTHER_SUPI = ("supi", "imsi-001010000000002")

type _Ids = tuple[str, ...]


def _build(
    frame: int, msg_type: str, *ids: _Ids, sub: int = 0, txn: str | None = None
) -> MessageRecord:
    changes = {}
    if txn is not None:
        is_answer = msg_type.endswith((".response", "Response", "Answer"))
        changes = {"txn": txn, "kind": "response" if is_answer else "request"}
        if is_answer:
            changes |= {"src_ip": "192.0.2.2", "dst_ip": "192.0.2.1"}
            ports = {"src_port": 2000, "dst_port": 1000}
            changes |= ports  # type: ignore[arg-type]
    return build_message(
        frame,
        msg_type,
        at=frame,
        sub=sub,
        parent_sub=0 if sub else None,
        ids=[
            {
                "kind": kind,
                "value": value,
                "scope": rest[0] if rest else None,
                "role": rest[1] if len(rest) > 1 else None,
            }
            for kind, value, *rest in ids
        ],
        **changes,
    )


def _attach() -> list[MessageRecord]:
    """The UE at the first MME: NAS names the subscriber and the GUTI."""
    connection = ("mme_ue_s1ap_id", "1", "MME 1")
    return [
        _build(1, "s1ap.InitialContextSetupRequest", connection, SGW_TUNNEL),
        _build(1, "nas-eps.AttachAccept", GUTI, sub=1),
        _build(2, "s1ap.UplinkNASTransport", connection),
        _build(2, "nas-eps.IdentityResponse", IMSI, sub=1),
    ]


def _list_owners(*records: MessageRecord) -> dict[int, str | None]:
    result = correlate_messages(records, LINK_RULES, "cr-111111111111")
    assert result.quality.correlation_conflicts == 0
    owners = {
        int(item.message_key.split(".")[0]): item.ue_id
        and item.ue_id.rpartition("-")[2]
        for item in result.timeline
    }
    return dict(sorted(owners.items()))


def test_given_new_mme_when_ue_shows_guti_then_same_ue() -> None:
    connection = ("mme_ue_s1ap_id", "9", "MME 2")

    owners = _list_owners(
        *_attach(),
        # Tracking Area Update with no user plane: only the GUTI is the same.
        _build(3, "s1ap.InitialUEMessage", ("enb_ue_s1ap_id", "4", "eNB 2")),
        _build(3, "nas-eps.TrackingAreaUpdateRequest", GUTI, sub=1),
        _build(
            4,
            "gtpv2.ContextRequest",
            ("fteid", "0xa", "m2", "s10_mme"),
            txn="1",
        ),
        _build(4, "nas-eps.TrackingAreaUpdateRequest", GUTI, sub=1),
        _build(5, "gtpv2.ContextResponse", IMSI, txn="1"),
        _build(
            6,
            "s1ap.DownlinkNASTransport",
            connection,
            ("enb_ue_s1ap_id", "4", "eNB 2"),
        ),
        _build(6, "nas-eps.TrackingAreaUpdateAccept", NEW_GUTI, sub=1),
    )

    assert set(owners.values()) == {"1"}


def test_given_new_mme_alone_when_context_answers_then_subscriber_known() -> (
    None
):
    # The trace starts after the attach.
    owners = _list_owners(
        _build(3, "s1ap.InitialUEMessage", ("enb_ue_s1ap_id", "4", "eNB 2")),
        _build(3, "nas-eps.TrackingAreaUpdateRequest", GUTI, sub=1),
        _build(4, "gtpv2.ContextRequest", txn="1"),
        _build(4, "nas-eps.TrackingAreaUpdateRequest", GUTI, sub=1),
        _build(5, "gtpv2.ContextResponse", IMSI, txn="1"),
        _build(6, "diameter.s6a.UpdateLocationRequest", IMSI),
    )

    assert owners == {3: "1", 4: "1", 5: "1", 6: "1"}


def test_given_s1_handover_to_new_mme_when_correlated_then_same_ue() -> None:
    connection = ("mme_ue_s1ap_id", "9", "MME 2")

    owners = _list_owners(
        *_attach(),
        _build(3, "s1ap.HandoverRequired", ("mme_ue_s1ap_id", "1", "MME 1")),
        _build(
            4,
            "gtpv2.ForwardRelocationRequest",
            IMSI,
            ("fteid", *SGW_TUNNEL[1:], "s1u_sgw"),
        ),
        # The target side starts before the UE comes. Its number was the one
        # of another UE.
        _build(5, "s1ap.HandoverRequest", connection, SGW_TUNNEL),
        _build(
            6,
            "s1ap.HandoverRequestAcknowledge",
            connection,
            ("enb_ue_s1ap_id", "4", "eNB 2"),
        ),
        _build(
            7, "s1ap.UEContextReleaseComplete", ("mme_ue_s1ap_id", "1", "MME 1")
        ),
        _build(9, "s1ap.UplinkNASTransport", connection),
        # The first MME gives the number of the source side again.
        _build(
            10,
            "s1ap.DownlinkNASTransport",
            ("mme_ue_s1ap_id", "1", "MME 1"),
            ("enb_ue_s1ap_id", "8", "eNB 1"),
        ),
    )

    assert {owners.pop(10)} == {"2"}
    assert set(owners.values()) == {"1"}


def test_given_path_switch_when_correlated_then_source_connection() -> None:
    owners = _list_owners(
        *_attach(),
        _build(
            3,
            "s1ap.PathSwitchRequest",
            ("mme_ue_s1ap_id", "1", "MME 1"),
            ("enb_ue_s1ap_id", "4", "eNB 2"),
        ),
        _build(4, "s1ap.UplinkNASTransport", ("enb_ue_s1ap_id", "4", "eNB 2")),
    )

    assert set(owners.values()) == {"1"}


def test_given_guti_of_other_mme_when_given_again_then_other_ue() -> None:
    owners = _list_owners(
        *_attach(),
        _build(3, "nas-eps.AttachComplete"),
        _build(
            4, "s1ap.DownlinkNASTransport", ("mme_ue_s1ap_id", "2", "MME 1")
        ),
        _build(4, "nas-eps.AttachAccept", GUTI, sub=1),
        _build(5, "s1ap.InitialUEMessage", ("enb_ue_s1ap_id", "4", "eNB 2")),
        _build(5, "nas-eps.TrackingAreaUpdateRequest", GUTI, sub=1),
    )

    assert (owners[1], owners[4], owners[5]) == ("1", "2", "2")


def test_given_new_amf_when_context_moves_then_same_ue() -> None:
    owners = _list_owners(
        _build(1, "ngap.InitialUEMessage", ("ran_ue_ngap_id", "1", "gNB 2")),
        _build(1, "nas-5gs.RegistrationRequest", FIVEG_GUTI, sub=1),
        _build(
            2, "sbi.Namf_Communication_UEContextTransfer", CONTEXT_ID, txn="1"
        ),
        _build(2, "nas-5gs.RegistrationRequest", FIVEG_GUTI, sub=1),
        _build(
            3,
            "sbi.Namf_Communication_UEContextTransfer.response",
            SUPI,
            txn="1",
        ),
        _build(4, "sbi.Nudm_UECM_Registration", SUPI),
        _build(
            5, "sbi.Namf_Communication_RegistrationStatusUpdate", CONTEXT_ID
        ),
    )

    assert set(owners.values()) == {"1"}


def test_given_context_id_again_when_other_ue_moves_then_apart() -> None:
    def move(frame: int, supi: _Ids) -> list[MessageRecord]:
        transfer = "sbi.Namf_Communication_UEContextTransfer"
        update = "sbi.Namf_Communication_RegistrationStatusUpdate"
        txn = str(frame)
        return [
            _build(frame, transfer, CONTEXT_ID, txn=txn),
            _build(frame + 1, f"{transfer}.response", supi, txn=txn),
            _build(frame + 2, update, CONTEXT_ID),
        ]

    owners = _list_owners(*move(1, SUPI), *move(4, OTHER_SUPI))

    assert list(owners.values()) == ["1", "1", "1", "2", "2", "2"]


def test_given_supi_as_context_id_when_asked_then_subscriber_stays_one() -> (
    None
):
    # The name of a subscriber never ends, although this request gives a
    # number with the same value.
    by_supi = ("ue_context_id", SUPI[1])

    owners = _list_owners(
        _build(1, "sbi.Nudm_SDM_Get", SUPI),
        _build(2, "sbi.Namf_Communication_UEContextTransfer", by_supi, txn="1"),
        _build(
            3,
            "sbi.Namf_Communication_UEContextTransfer.response",
            SUPI,
            txn="1",
        ),
        _build(4, "sbi.Nudm_SDM_Get", SUPI),
    )

    assert set(owners.values()) == {"1"}


def test_given_binding_of_pcf_when_deleted_then_ue_of_the_session() -> None:
    binding = ("binding_id", "3", "BSF")
    register = "sbi.Nbsf_Management_Register"

    owners = _list_owners(
        _build(1, register, SUPI, txn="1"),
        _build(2, f"{register}.response", binding, txn="1"),
        _build(3, "sbi.Nbsf_Management_Deregister", binding),
        _build(4, register, OTHER_SUPI, txn="2"),
        _build(5, f"{register}.response", binding, txn="2"),
        _build(6, "sbi.Nbsf_Management_Deregister", binding),
    )

    assert list(owners.values()) == ["1", "1", "1", "2", "2", "2"]


@pytest.mark.parametrize(
    ("protocol", "reset", "core", "radio"),
    [
        ("s1ap", "s1ap.Reset", "mme_ue_s1ap_id", "enb_ue_s1ap_id"),
        ("ngap", "ngap.NGReset", "amf_ue_ngap_id", "ran_ue_ngap_id"),
    ],
)
def test_given_reset_when_numbers_come_again_then_other_ue(
    protocol: str, reset: str, core: str, radio: str
) -> None:
    def build(frame: int, number: str) -> MessageRecord:
        return _build(
            frame,
            f"{protocol}.UplinkNASTransport",
            (core, number, "Core 1"),
            (radio, number, "Radio 1"),
        )

    ended = _build(
        3, reset, (core, "1", "Core 1"), (radio, "1", "Radio 1")
    ).model_copy(update={"flags": (MessageFlag.MULTI_UE,)})

    owners = _list_owners(
        build(1, "1"), build(2, "2"), ended, build(5, "1"), build(6, "2")
    )

    # The reset lists only the first of the two connections.
    assert owners == {1: "1", 2: "2", 3: None, 5: "3", 6: "2"}
