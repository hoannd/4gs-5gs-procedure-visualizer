"""Compare the SBI of a cut lab trace with that of the whole trace (C.3.7)."""

import json
from dataclasses import replace
from pathlib import Path
from tempfile import gettempdir

import pytest
from ruamel.yaml import YAML

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.pipeline_factory import read_decoding_setup
from psim_adapters.test.worker.golden_traces import ROOT
from psim_adapters.wireshark.part_decoding import (
    DecodingProcesses,
    RecordSource,
    decode_trace,
)
from psim_adapters.wireshark.profile import WiresharkProfile
from psim_adapters.wireshark.programs import run_program
from psim_adapters.wireshark.trace_lanes import PartSizes
from psim_adapters.wireshark.tshark_message_records_adapter import (
    build_field_request,
)
from psim_core.decoding.decoding_rules import DecodingRules
from psim_core.decoding.notifications import NotificationNamer
from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.message_record import MessageFlag
from psim_core.model.vocabulary import DecodeQuality, MessageKind
from psim_core.test.pipeline_samples import NAS_NOTES

pytestmark = pytest.mark.integration

GOLDEN = ROOT / "test/golden"
SETUP = read_decoding_setup(ROOT / "content")
PROFILE = WiresharkProfile.load(ROOT / "content")
FILES = PROFILE.build_files(PROFILE.describe())
SBI = "sbi"
NOTIFICATION = "sbi.Nnrf_NFManagement_NFStatusNotify"
SMALL_PARTS = PartSizes(
    undivided_frames=0, range_frames=60, connection_bytes=60_000
)
UNKNOWN_TYPES = {
    "http2.request.unknown",
    "http2.request.unknown.response",
    "sbi.unknown",
    "sbi.unknown.response",
}

# The time and the place of a message. Its frame number changes with a cut.
type _Place = tuple[int, str | None, int | None, int]


def _get_trace(name: str) -> Path:
    (trace,) = (GOLDEN / name).glob("*.pcapng")
    return trace


def _read_records(
    name: str,
    trace: Path,
    sizes: PartSizes = PartSizes(),  # noqa: B008
    rules: DecodingRules = SETUP.rules,
) -> dict[_Place, MessageRecord]:
    nodes = YAML(typ="safe").load(
        (GOLDEN / name / "topology.yaml").read_text(encoding="utf-8")
    )
    topology = TopologyMap.from_json(
        json.dumps(nodes | {"trace": f"sha256:{'0' * 64}"}).encode()
    )
    source = RecordSource(
        rules, topology, FILES, build_field_request(SETUP), NAS_NOTES
    )
    processes = DecodingProcesses(
        2, TemporaryArea(Path(gettempdir(), "psim-test"))
    )
    records = NotificationNamer(rules.adapters).name(
        decode_trace(source, trace, processes, sizes)
    )
    return {(r.ts, r.src_ip, r.src_port, r.sub): r for r in records}


@pytest.mark.parametrize(
    ("name", "first_frame"),
    [
        ("lab/5g/3a", 300),
        ("lab/5g/3a", 700),
        ("lab/5g/5a", 800),
        ("long/5g/one-ue", 900),
        ("long/5g/three-ues", 1000),
    ],
)
def test_given_cut_connection_when_read_then_partial_and_no_guess(
    name: str, first_frame: int, tmp_path: Path
) -> None:
    whole, late = _get_trace(name), tmp_path / "late.pcapng"
    run_program(["editcap", "-r", str(whole), str(late), f"{first_frame}-9999"])

    expected = {
        place: record
        for place, record in _read_records(name, whole).items()
        if record.frame >= first_frame and record.protocol == SBI
    }
    actual = {
        place: record
        for place, record in _read_records(name, late).items()
        if record.protocol == SBI
    }

    # No message is lost, and each name is right or says "unknown".
    assert actual.keys() == expected.keys()
    unknown = []
    for place, record in actual.items():
        if record.msg_type == expected[place].msg_type:
            continue
        assert record.msg_type in UNKNOWN_TYPES
        assert record.decode_quality is DecodeQuality.PARTIAL
        unknown.append(record)
    assert any(MessageFlag.HPACK_MISSING in r.flags for r in unknown)
    # A message with another lost header keeps its name.
    assert any(
        MessageFlag.HPACK_MISSING in record.flags
        and record.decode_quality is DecodeQuality.FULL
        for record in actual.values()
    )


def test_given_cut_connection_when_read_in_parts_then_same_records(
    tmp_path: Path,
) -> None:
    name, late = "lab/5g/5a", tmp_path / "late.pcapng"
    run_program(["editcap", "-r", str(_get_trace(name)), str(late), "800-9999"])

    whole = _read_records(name, late)

    assert _read_records(name, late, SMALL_PARTS) == whole


def test_given_whole_trace_when_read_then_no_header_is_lost() -> None:
    records = _read_records("lab/5g/3a", _get_trace("lab/5g/3a"))

    assert not [
        r.key for r in records.values() if MessageFlag.HPACK_MISSING in r.flags
    ]


def test_given_multipart_when_read_then_each_part_is_a_message() -> None:
    records = list(_read_records("lab/5g/5a", _get_trace("lab/5g/5a")).values())
    by_key = {record.key: record for record in records}
    parts: dict[str, list[str]] = {}
    for record in records:
        parent = by_key.get(record.parent_key or "")
        if parent is not None and parent.protocol == SBI:
            assert record.interface == parent.interface
            assert record.decode_quality is DecodeQuality.FULL
            parts.setdefault(parent.key, []).append(
                f"{record.protocol} {record.msg_name}"
                if record.protocol == "ngap"
                else record.protocol
            )

    found = {
        (by_key[key].msg_type, tuple(protocols))
        for key, protocols in parts.items()
        if by_key[key].kind is MessageKind.REQUEST
    }
    # The JSON part is the SBI message itself.
    assert found == {
        ("sbi.Nsmf_PDUSession_CreateSMContext", ("nas-5gs",)),
        (
            "sbi.Namf_Communication_N1N2MessageTransfer",
            (
                "nas-5gs",
                "ngap PDU Session Resource Setup Request Transfer",
            ),
        ),
        (
            "sbi.Nsmf_PDUSession_UpdateSMContext",
            ("ngap PDU Session Resource Setup Response Transfer",),
        ),
    }


def _build_rules_without_header() -> DecodingRules:
    """Return the rules for a node that sends no name of a notification."""
    adapters = []
    for adapter in SETUP.rules.adapters:
        mapping = adapter.message.notifications
        if mapping is None:
            adapters.append(adapter)
            continue
        types = tuple(
            rule.model_copy(update={"id": rule.id or "callback_uri"})
            for rule in mapping.types
        )
        changed = mapping.model_copy(
            update={"header": "no-such-header", "types": types}
        )
        message = adapter.message.model_copy(update={"notifications": changed})
        adapters.append(adapter.model_copy(update={"message": message}))
    return replace(SETUP.rules, adapters=tuple(adapters))


def test_given_no_header_when_address_is_known_then_same_name() -> None:
    name = "lab/5g/1a"
    trace = _get_trace(name)

    by_header = _read_records(name, trace)
    by_address = _read_records(name, trace, rules=_build_rules_without_header())

    types = {place: r.msg_type for place, r in by_header.items()}
    assert {NOTIFICATION, f"{NOTIFICATION}.response"} <= set(types.values())
    assert {place: r.msg_type for place, r in by_address.items()} == types
