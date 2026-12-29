import copy
import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

from check_traces import check_directory, check_golden, load_document
from wireshark_image import FieldCheckError, WiresharkImage

GOLDEN = Path(__file__).resolve().parents[3] / "test" / "golden"
SCHEMAS = GOLDEN / "schemas"
TRACE = b"not a real trace"

HANDOVER: dict[str, Any] = {
    "schema_version": 1,
    "variant": "4g/3a",
    "source": "lab",
    "captured_on": "2026-12-25",
    "captured_by": "a person",
    "files": [
        {
            "name": "lab-4g-3a.pcapng",
            "source_sha256": hashlib.sha256(TRACE).hexdigest(),
            "point": "core-host",
            "interface": "br-core",
            "filter": "sctp",
            "started_before_nf": True,
        }
    ],
    "software": {"core": "a 1", "ran": "b 1", "ue": "c 1"},
    "topology": "topology.yaml",
    "ports": {"sbi": None, "nonstandard": []},
    "nas_algorithms": {"ciphering": "EEA0", "integrity": "EIA2"},
    "keys": {"nas": "none", "tls": "none"},
    "timers": {},
    "actions": [{"at": "2026-12-25T10:02:05Z", "do": "start the UE"}],
}
CHECKLIST: dict[str, Any] = {
    "schema_version": 1,
    "trace": "lab-4g-3a.pcapng",
    "status": "draft",
    "prepared_by": "a person",
    "confirmed_by": None,
    "confirmed_on": None,
    "frames": 3,
    "protocols": {
        "s1ap": {
            "count_field": "s1ap.procedureCode",
            "frames": 2,
            "pdus": 3,
            "several": {"3": 2},
        }
    },
    "procedure": {
        "variant": "4g/3a",
        "messages": [
            {
                "step": "s2",
                "frame": 2,
                "from": "eNB",
                "to": "MME",
                "message": "UEContextReleaseRequest",
                "fields": {"s1ap.procedureCode": ["18"]},
            }
        ],
    },
}


class FakeWiresharkImage(WiresharkImage):
    """Answer as a tshark that reads a trace of three frames."""

    def read(self, command: list[str], **_: object) -> str:
        if "s1ap" in command:
            return "2\t18\n3\t23\x1f23\n"
        if "frame.number in {2}" in command:
            return "2\t18\n"
        return "1\n2\n3\n"


def write_trace(
    golden: Path,
    handover: dict[str, Any],
    checklist: dict[str, Any],
    name: str = "lab/4g/3a",
) -> Path:
    directory = golden / name
    directory.mkdir(parents=True)
    (directory / "lab-4g-3a.pcapng").write_bytes(TRACE)
    (directory / "topology.yaml").write_text("nodes: []", encoding="utf-8")
    # JSON is also YAML.
    (directory / "handover.yaml").write_text(json.dumps(handover), "utf-8")
    (directory / "checklist.yaml").write_text(json.dumps(checklist), "utf-8")
    return directory


def get_failures(
    directory: Path, image: WiresharkImage | None = None
) -> list[str]:
    findings = check_directory(directory, SCHEMAS, image)
    return [finding.subject for finding in findings if finding.is_failure]


def test_given_equal_documents_when_checked_then_no_failure(
    tmp_path: Path,
) -> None:
    directory = write_trace(tmp_path, HANDOVER, CHECKLIST)

    assert get_failures(directory, FakeWiresharkImage("fake")) == []


def build_long_documents(
    variants: list[str],
) -> tuple[dict[str, Any], dict[str, Any]]:
    handover = {key: val for key, val in HANDOVER.items() if key != "variant"}
    checklist = copy.deepcopy(CHECKLIST)
    procedure = checklist.pop("procedure")
    checklist["procedures"] = [
        procedure | {"variant": name} for name in ("4g/1a", "4g/3a")
    ]
    return handover | {"variants": variants}, checklist


@pytest.mark.parametrize(
    ("variants", "failures"),
    [
        (["4g/1a", "4g/3a"], []),
        (["4g/3a", "4g/1a"], ["4g/one-ue variant"]),
    ],
)
def test_given_long_trace_when_checked_then_variants_agree(
    tmp_path: Path, variants: list[str], failures: list[str]
) -> None:
    documents = build_long_documents(variants)
    directory = write_trace(tmp_path, *documents, name="long/4g/one-ue")

    assert get_failures(directory, FakeWiresharkImage("fake")) == failures


@pytest.mark.parametrize(
    ("second", "failures"),
    [("UE 2", []), ("UE 3", ["lab-4g-3a.pcapng UEs"])],
)
def test_given_several_ues_when_checked_then_names_agree(
    tmp_path: Path, second: str, failures: list[str]
) -> None:
    handover, checklist = build_long_documents(["4g/1a", "4g/3a"])
    handover["subscribers"] = [
        {"name": name, "imsi": f"00101000000000{name[-1]}", "ran": "eNB"}
        for name in ("UE 1", "UE 2")
    ]
    for procedure, name in zip(
        checklist["procedures"], ("UE 1", second), strict=True
    ):
        procedure["ue"] = name
    directory = write_trace(
        tmp_path, handover, checklist, name="long/4g/three-ues"
    )

    assert get_failures(directory, FakeWiresharkImage("fake")) == failures


def test_given_key_log_when_checked_then_tshark_opens_tls(
    tmp_path: Path,
) -> None:
    commands: list[list[str]] = []

    class RecordingImage(FakeWiresharkImage):
        def read(self, command: list[str], **_: object) -> str:
            commands.append(command)
            return super().read(command)

    handover = HANDOVER | {
        "ports": {"sbi": 7777, "nonstandard": []},
        "keys": {"nas": "none", "tls": "sslkeylog.txt"},
    }
    directory = write_trace(tmp_path, handover, CHECKLIST)
    (directory / "keys").mkdir()
    (directory / "keys" / "sslkeylog.txt").write_text("", "utf-8")

    assert get_failures(directory, RecordingImage("fake")) == []
    assert commands
    for command in commands:
        assert "tcp.port==7777,tls" in command
        assert "tls.keylog_file:/work/keys/sslkeylog.txt" in command


def test_given_changed_trace_when_checked_then_hash_fails(
    tmp_path: Path,
) -> None:
    directory = write_trace(tmp_path, HANDOVER, CHECKLIST)
    (directory / "lab-4g-3a.pcapng").write_bytes(b"other")

    assert get_failures(directory) == ["4g/3a lab-4g-3a.pcapng sha256"]


def test_given_real_trace_when_checked_then_source_fails(
    tmp_path: Path,
) -> None:
    directory = write_trace(tmp_path, HANDOVER | {"source": "real"}, CHECKLIST)

    assert get_failures(directory) == ["4g/3a source"]


def test_given_key_file_missing_when_checked_then_key_fails(
    tmp_path: Path,
) -> None:
    keys = {"nas": "sim.yaml", "tls": "none"}
    directory = write_trace(tmp_path, HANDOVER | {"keys": keys}, CHECKLIST)

    assert get_failures(directory) == ["4g/3a keys/sim.yaml"]


@pytest.mark.parametrize("field", sorted(set(HANDOVER) - {"schema_version"}))
def test_given_field_missing_when_checked_then_error(
    tmp_path: Path, field: str
) -> None:
    handover = {key: val for key, val in HANDOVER.items() if key != field}
    directory = write_trace(tmp_path, handover, CHECKLIST)

    with pytest.raises(FieldCheckError, match=field):
        check_directory(directory, SCHEMAS, None)


def test_given_other_counts_and_values_when_checked_then_both_fail(
    tmp_path: Path,
) -> None:
    checklist = copy.deepcopy(CHECKLIST)
    checklist["protocols"]["s1ap"]["several"] = {"2": 2}
    fields = checklist["procedure"]["messages"][0]["fields"]
    fields["s1ap.procedureCode"] = ["23"]
    directory = write_trace(tmp_path, HANDOVER, checklist)

    assert get_failures(directory, FakeWiresharkImage("fake")) == [
        "lab-4g-3a.pcapng s1ap",
        "lab-4g-3a.pcapng s2 frame 2 s1ap.procedureCode",
    ]


@pytest.mark.parametrize(
    "change",
    [
        {"status": "confirmed"},
        {"confirmed_by": "a person", "confirmed_on": "2026-12-25"},
    ],
)
def test_given_status_without_same_reader_when_loaded_then_error(
    tmp_path: Path, change: dict[str, str]
) -> None:
    directory = write_trace(tmp_path, HANDOVER, CHECKLIST | change)

    with pytest.raises(FieldCheckError, match="confirmed_by"):
        load_document(
            directory / "checklist.yaml", SCHEMAS / "checklist-1.json"
        )


def test_given_no_trace_when_checked_then_error(tmp_path: Path) -> None:
    with pytest.raises(FieldCheckError, match="no trace"):
        check_golden(tmp_path, None)


def test_given_committed_traces_when_checked_then_files_agree() -> None:
    findings = check_golden(GOLDEN, None)

    assert [str(item) for item in findings if item.is_failure] == []
    assert {item.subject for item in findings} >= {
        "4g/3a variant",
        "5g/3a variant",
    }
