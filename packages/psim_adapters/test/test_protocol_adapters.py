"""Compare content/adapters with the registers of SAD-PSIM-001."""

import re
import shutil
from pathlib import Path

import pytest

from psim_adapters.input_files import read_adapter_files, read_decoding_rules
from psim_adapters.pipeline_factory import read_decoding_setup
from psim_adapters.wireshark.tshark_message_records_adapter import (
    build_field_request,
)
from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import compute_files_rev
from psim_core.test.sad_contract import SAD

CONTENT = Path(__file__).resolve().parents[3] / "content"
RULES = read_decoding_rules(CONTENT)
# The work package R1-08 brings the adapters of these protocols.
LATER = {"x2ap", "xnap"}
# ADR-PSIM-031 adds these fields for the IP address of the UE. Annex Z.1 gets
# them with the next version of the SAD, and then this set goes away.
_NEW_FIELDS = {
    "diameter.Framed-IP-Address.IPv4",
    # ADR-PSIM-047 adds the network of a GUTI and of a 5G-GUTI.
    "e212.guami.mcc",
    "e212.guami.mnc",
    "e212.gummei.mcc",
    "e212.gummei.mnc",
    # ADR-PSIM-042 adds the parts of a SUCI.
    "e212.mcc",
    "e212.mnc",
    "nas-5gs.mm.suci.pki",
    "nas-5gs.mm.suci.routing_indicator",
    "nas-5gs.mm.suci.scheme_output",
    "gtpv2.pdn_addr_and_prefix.ipv4",
    "nas-5gs.sm.pdu_addr_inf_ipv4",
    "nas-eps.esm.pdn_ipv4",
    # ADR-PSIM-044 adds the tunnels that forward data in a handover, and
    # the tunnel of an Error Indication.
    "gtp.gsn_ipv4",
    "gtp.teid_data",
    "s1ap.dL_gTP_TEID",
    "s1ap.dL_transportLayerAddress",
    "s1ap.transportLayerAddress",
    "s1ap.uL_GTP_TEID",
    "s1ap.uL_TransportLayerAddress",
}
# ADR-PSIM-044 adds these names to table Z3-3.
_NEW_NAMES = {
    "gtp.EchoRequest",
    "gtp.EchoResponse",
    "gtp.SupportedExtensionHeadersNotification",
    "gtpv2.ForwardAccessContextAcknowledge",
    "gtpv2.ForwardAccessContextNotification",
    "gtpv2.RelocationCancelRequest",
    "gtpv2.RelocationCancelResponse",
}
_REGISTER_NAME = re.compile(
    r"`((?:s1ap|x2ap|ngap|xnap|nas-eps|nas-5gs|gtpv2|gtp|pfcp|diameter)"
    r"\.[A-Za-z0-9.]+)`"
)


def _read_part(name: str) -> str:
    (path,) = SAD.glob(f"{name}_*.md")
    return path.read_text(encoding="utf-8")


def test_given_registers_of_sad_when_compared_then_names_are_known() -> None:
    text = _read_part("Z03")
    names = {
        name
        for table in ("Bảng Z3-3", "Bảng Z3-5")
        for line in text.partition(f"**{table}")[2].splitlines()[2:]
        if line.startswith("|")
        for name in _REGISTER_NAME.findall(line.split("|")[1])
        if name.partition(".")[0] not in LATER
    }
    known = {
        message.type
        for adapter in RULES.adapters
        for message in (
            *(adapter.message.types or {}).values(),
            *(rule.set for rule in adapter.message.rules),
        )
    }

    assert len(names) > 60
    assert names - known == set()
    assert known - names == {
        # This message has no code, so the register names it only in its text.
        "nas-eps.ServiceRequest",
        *_NEW_NAMES,
    }


def test_given_fields_of_adapters_when_compared_then_z1_has_them() -> None:
    catalogue = set(re.findall(r"`([A-Za-z0-9_.-]+)`", _read_part("Z01")))

    missing = {
        name
        for names in RULES.list_fields().values()
        for name in names
        if name not in catalogue
    }

    assert missing == _NEW_FIELDS


def test_given_content_when_read_then_revision_covers_each_rule_file() -> None:
    assert RULES.adapter_rev == compute_files_rev(read_adapter_files(CONTENT))
    assert {adapter.detect for adapter in RULES.adapters} <= {
        protocol.name for protocol in RULES.dissection.protocols
    }


def test_given_lists_when_compared_then_each_adapter_field_has_a_rule() -> None:
    # A field without a rule is right, but its frames need the slow tree.
    wanted = build_field_request(read_decoding_setup(CONTENT)).by_protocol

    assert RULES.frame_lists.protocols
    for lists in RULES.frame_lists.protocols:
        protocol = RULES.dissection.find_protocol(lists.name)
        assert protocol is not None
        # The value of this field is the kind of the PDU.
        assert len(protocol.message_fields) == 1
        known = {*protocol.message_fields, *lists.list_fields()}
        assert set(wanted[lists.name]) <= known


def test_given_two_adapters_for_one_protocol_when_read_then_refused(
    tmp_path: Path,
) -> None:
    content = tmp_path / "content"
    shutil.copytree(CONTENT / "adapters", content / "adapters")
    copy = content / "adapters" / "copy.yaml"
    shutil.copy(content / "adapters" / "sbi.yaml", copy)

    with pytest.raises(InputDataError, match="two adapters"):
        read_decoding_rules(content)
