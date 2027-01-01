"""The rows of table G3-2 that hold for the results of each golden trace.

`it_invariants_of_runs.py` and `it_invariants_of_access.py` have the others.
"""

import json
import re
from collections.abc import Iterator, Mapping
from fnmatch import fnmatch
from hashlib import sha256
from pathlib import Path
from typing import Any, Final

import pytest
from jsonschema import Draft202012Validator
from ruamel.yaml import YAML

from psim_adapters.input_files import read_input_file
from psim_adapters.wireshark.pcapng_reader import read_frames
from psim_cli.test.golden.golden_run import GOLDEN, GoldenRun
from psim_cli.test.golden.golden_traces import KEY_LOG, ONE_CASE, Golden
from psim_core.model import (
    DecodeManifest,
    EvidencePack,
    MessageDetail,
    TopologyMap,
)
from psim_core.model.artifact_paths import (
    CORRELATION_FILE,
    DETECTION_FILE,
    INGEST_REPORT_FILE,
    MANIFEST_FILE,
    PACK_FILE,
    PROBE_REPORT_FILE,
    TOPOLOGY_DRAFT_FILE,
    TOPOLOGY_FILE,
)
from psim_core.model.catalog import UEIdentifier
from psim_core.model.contract import Contract
from psim_core.model.decode_manifest import compute_manifest_id
from psim_core.model.identifiers import compute_trace_id
from psim_core.model.message_detail import DetailNode
from psim_core.model.privacy_rules import (
    PRIVACY_RULES_FILE,
    PrivacyRules,
    ValueKind,
)
from psim_core.model.run_records import (
    CorrelationRun,
    DetectionRun,
    compute_correlation_rev,
    compute_detection_rev,
)
from psim_core.model.topology_draft import TopologyDraft
from psim_core.model.trace_reports import IngestReport, ProbeReport
from psim_core.publication.leak_scanner import LeakScanner
from psim_core.publication.real_values import RealValue, list_ue_values

pytestmark = pytest.mark.integration

ROOT: Final = GOLDEN.parents[1]
RULES: Final = read_input_file(
    ROOT / "content" / PRIVACY_RULES_FILE, PrivacyRules
)
# How the IMSIs and the IMEIs of all test SIMs and test phones start.
LAB_NUMBERS: Final = ("00101000000", "353490069873", "437081612581")
KEY_BYTES: Final = 8
TOPOLOGY_YAML: Final = "topology.yaml"
SIM_KEYS: Final = "keys/sim.yaml"
# The Key Store, the secrets for the false values, and the trace itself. A
# trace has keys too: a node sends them to another one.
PLACES_WITH_KEYS: Final = ("keys", "vault")

# The schema of each JSON file that a run writes, and its part of the schema.
SCHEMAS: Final[Mapping[str, tuple[str, str | None]]] = {
    "evidence/*/mf-*/manifest.json": ("decode-manifest-1", None),
    "evidence/*/mf-*/topology.json": ("topology-map-1", None),
    "evidence/*/mf-*/decipher-report.json": (
        "run-records-1",
        "decipher_report",
    ),
    "evidence/*/mf-*/decode-report.json": ("run-records-1", "decode_report"),
    "evidence/*/mf-*/nas-notes.json": ("run-records-1", "nas_notes"),
    "evidence/*/mf-*/run.json": ("run-records-1", "run_json"),
    "evidence/*/correlate/*/correlation.json": (
        "run-records-1",
        "correlation_json",
    ),
    "evidence/*/detect/*/detection.json": ("run-records-1", "detection_json"),
    "evidence/*/messages/*.json": ("message-detail-1", None),
    "packs/*/pack.json": ("evidence-pack-1", "pack_json"),
    "packs/*/bindings.json": ("evidence-pack-1", "bindings_json"),
    "packs/*/messages/*.json": ("message-detail-1", None),
    "publish/evidence/index.json": ("evidence-pack-1", "index_json"),
    "publish/evidence/*/pack.json": ("evidence-pack-1", "pack_json"),
    "publish/evidence/*/bindings.json": ("evidence-pack-1", "bindings_json"),
    "publish/evidence/*/messages/*.json": ("message-detail-1", None),
    "publish/current.json": ("built-content-1", "current_json"),
}
# These have no schema in annex Z.2, so their class is the contract.
CLASSES: Final[Mapping[str, type[Contract]]] = {
    INGEST_REPORT_FILE: IngestReport,
    PROBE_REPORT_FILE: ProbeReport,
    TOPOLOGY_DRAFT_FILE: TopologyDraft,
}
CONTENT_SCHEMAS: Final[Mapping[str, tuple[str, str | None]]] = {
    "publish/scenario/*/index.json": ("built-content-1", "scenario_index_json"),
    "publish/scenario/*/?g/*.json": ("built-content-1", "variant_json"),
    "publish/spec/*/index.json": ("built-content-1", "spec_index_json"),
    "publish/spec/*/*.json": ("spec-entry-1", None),
}


@pytest.mark.invariant("Riêng tư ở pack")
def test_given_known_sim_when_published_then_no_file_of_a_pack_names_it(
    golden: Golden,
) -> None:
    run = golden.run
    scanner = LeakScanner([*_list_ue_values(run), *_list_addresses(golden)])
    packs = [item.pack for item in run.evidence]
    files = _list_published_files(run)
    messages = [
        MessageDetail.from_json(path.read_bytes())
        for path in files
        if path.parent.name == "messages"
    ]

    assert packs
    assert messages
    assert {pack.privacy_profile for pack in packs} == {"pseudonymized"}
    # The same scan finds the nodes in the messages before the filter.
    assert any(map(scanner.scan, run.details.values()))
    assert [
        path.relative_to(run.publish)
        for path in files
        if scanner.scan_text(path.read_text(encoding="utf-8"))
    ] == []
    # Also in the bytes of each message, which are Base64 in the file.
    assert [leak for item in messages for leak in scanner.scan(item)] == []
    assert [item.key for item in messages if _has_lab_number(item)] == []


@pytest.mark.parametrize("golden", ONE_CASE, indirect=True)
@pytest.mark.invariant("Riêng tư ở pack")
def test_given_unfiltered_messages_when_scanned_then_sim_is_found(
    golden: Golden,
) -> None:
    """Show that the scan for the SIM can find it."""
    scanner = LeakScanner(_list_ue_values(golden.run))

    # Only the messages of an S1 Release never name their UE.
    assert any(map(scanner.scan, golden.run.details.values())) is (
        golden.run.checklist["procedure"]["variant"] != "4g/3a"
    )


@pytest.mark.invariant("Riêng tư ở log")
def test_given_golden_trace_when_all_stages_run_then_log_names_no_sim(
    golden: Golden,
) -> None:
    """Scan the program. `make e2e-log` scans the containers."""
    lines = golden.run.log.splitlines()
    scanner = LeakScanner(_list_ue_values(golden.run))

    assert "psim correlate" in lines
    # `psim probe` shows the nodes to the person who makes the Topology Map.
    assert [
        (line, kinds)
        for line in lines
        if (kinds := set(scanner.scan_text(line)) - {ValueKind.NODE_ADDRESS})
    ] == []


@pytest.mark.invariant("Key")
def test_given_keys_in_trace_when_published_then_no_pack_or_report_has_them(
    golden: Golden,
) -> None:
    run = golden.run
    keys = set(_list_keys_of_messages(run.details.values()))
    scanner = LeakScanner(keys)

    # The details in the Evidence Store are as the trace is (C.9.3).
    assert any(map(scanner.scan, run.details.values())) is bool(keys)
    assert [
        path.relative_to(run.data_dir)
        for path in _list_output_files(run)
        if not fnmatch(str(path), "*/evidence/*/messages/*")
        and scanner.scan_bytes(path.read_bytes())
    ] == []
    assert [
        leak
        for path in _list_published_files(run)
        if path.parent.name == "messages"
        for leak in scanner.scan(MessageDetail.from_json(path.read_bytes()))
    ] == []


@pytest.mark.parametrize("golden", ["long/5g/sbi-tls"], indirect=True)
@pytest.mark.invariant("Key")
def test_given_key_log_when_all_stages_run_then_no_output_has_a_secret(
    golden: Golden,
) -> None:
    run = golden.run
    lines = (golden.expected.parent / KEY_LOG).read_text("ascii").splitlines()
    secrets = [
        line.split()[2] for line in lines if line and not line.startswith("#")
    ]
    scanner = LeakScanner(RealValue(ValueKind.KEY, item) for item in secrets)

    assert secrets
    # The Key Store has them, so the scan can find them.
    (stored,) = (run.data_dir / "keys").glob("*.key")
    assert scanner.scan_bytes(stored.read_bytes())
    assert [
        path.relative_to(run.data_dir)
        for path in _list_files(run.data_dir)
        if path != stored and scanner.scan_bytes(path.read_bytes())
    ] == []


@pytest.mark.parametrize(
    "golden", ["long/4g/nas-ciphered", "long/5g/nas-ciphered"], indirect=True
)
@pytest.mark.invariant("Key")
def test_given_keys_of_sim_when_all_stages_run_then_no_pack_or_report_has_them(
    golden: Golden,
) -> None:
    """The pipeline cannot take K and OPc yet. A UDR of the lab sends them."""
    run = golden.run
    document = YAML(typ="safe").load(
        (golden.expected.parent / SIM_KEYS).read_text(encoding="utf-8")
    )
    scanner = LeakScanner(
        RealValue(ValueKind.KEY, str(sim[name]))
        for sim in document["sims"]
        for name in ("k", "opc")
    )

    assert [
        path.relative_to(run.data_dir)
        for path in _list_output_files(run)
        if not fnmatch(str(path), "*/evidence/*/messages/*")
        and scanner.scan_bytes(path.read_bytes())
    ] == []


@pytest.mark.invariant("Lược đồ")
def test_given_golden_trace_when_all_stages_run_then_each_json_file_fits(
    golden: Golden,
) -> None:
    data_dir = golden.run.data_dir
    validators = _build_validators(SCHEMAS)
    used = set()
    faults = []
    for path in sorted(data_dir.rglob("*.json")):
        name = path.relative_to(data_dir).as_posix()
        if name == TOPOLOGY_FILE or _find_pattern(name, CONTENT_SCHEMAS):
            # The input of the test, and the files of the next test.
            continue
        if path.name in CLASSES:
            CLASSES[path.name].from_json(path.read_bytes())
            continue
        pattern = _find_pattern(name, SCHEMAS)
        assert pattern is not None, f"{name} has no schema"
        used.add(pattern)
        faults += _list_faults(validators[pattern], path)

    assert faults == []
    assert used == set(SCHEMAS)


@pytest.mark.invariant("Lược đồ")
def test_given_content_when_built_then_each_json_file_fits(
    content: Path,
) -> None:
    validators = _build_validators(CONTENT_SCHEMAS)
    used = set()
    faults = []
    for path in sorted((content / "publish").rglob("*.json")):
        name = path.relative_to(content).as_posix()
        pattern = _find_pattern(name, CONTENT_SCHEMAS)
        assert pattern is not None, f"{name} has no schema"
        used.add(pattern)
        faults += _list_faults(validators[pattern], path)

    assert faults == []
    assert used == set(CONTENT_SCHEMAS)


@pytest.mark.invariant("Định danh")
def test_given_written_files_when_hashed_again_then_each_id_is_the_same(
    golden: Golden,
) -> None:
    run = golden.run
    (report,) = run.data_dir.glob(f"evidence/*/{INGEST_REPORT_FILE}")
    trace_id = report.parent.name
    ingest = IngestReport.from_json(report.read_bytes())
    vault = run.merged.parent

    assert compute_trace_id(read_frames(run.merged)) == trace_id
    assert ingest.trace_id == trace_id
    assert sorted(item.sha256 for item in ingest.files) == sorted(
        _hash(path) for path in (vault / "original").iterdir()
    )
    (path,) = report.parent.glob(f"probe/*/{PROBE_REPORT_FILE}")
    (draft_path,) = path.parent.glob(f"topology/*/{TOPOLOGY_DRAFT_FILE}")
    draft = TopologyDraft.from_json(draft_path.read_bytes())
    assert draft.inputs.probe_key == path.parent.name
    assert draft.inputs.compute_key() == draft_path.parent.name

    (path,) = report.parent.glob(f"*/{MANIFEST_FILE}")
    manifest = DecodeManifest.from_json(path.read_bytes())
    assert manifest.inputs.trace_id == trace_id
    assert compute_manifest_id(manifest.inputs) == path.parent.name
    topology = TopologyMap.from_json(path.with_name(TOPOLOGY_FILE).read_bytes())
    assert topology.compute_rev() == manifest.inputs.topology_rev
    assert (
        compute_trace_id(read_frames(run.derived))
        == run.decode_report.derived_trace.id
    )

    (path,) = path.parent.glob(f"correlate/*/{CORRELATION_FILE}")
    correlation = CorrelationRun.from_json(path.read_bytes())
    assert correlation.inputs.manifest_id == manifest.manifest_id
    assert compute_correlation_rev(correlation.inputs) == path.parent.name
    (path,) = run.data_dir.glob(f"evidence/*/*/detect/*/{DETECTION_FILE}")
    detection = DetectionRun.from_json(path.read_bytes())
    assert detection.inputs.correlation_rev == correlation.correlation_rev
    assert compute_detection_rev(detection.inputs) == path.parent.name

    packs = [
        *run.data_dir.glob(f"packs/*/{PACK_FILE}"),
        *run.publish.glob(f"evidence/*/{PACK_FILE}"),
    ]
    assert len(packs) == 2 * len(run.evidence) > 0
    for path in packs:
        pack = EvidencePack.from_json(path.read_bytes())
        assert pack.pack_id == path.parent.name
        assert {item.path: item.sha256 for item in pack.files} == {
            file.relative_to(path.parent).as_posix(): _hash(file)
            for file in _list_files(path.parent)
            if file != path
        }


def _list_ue_values(run: GoldenRun) -> list[RealValue]:
    """Return each identifier of a UE that S4 read in the trace."""
    return list(
        list_ue_values(
            (
                UEIdentifier(
                    kind=item.kind,
                    value=item.value,
                    valid_from=0,
                    valid_to=0,
                    evidence_key=record.key,
                )
                for record in run.records.values()
                for item in record.ids
            ),
            RULES,
        )
    )


def _list_addresses(golden: Golden) -> Iterator[RealValue]:
    topology = YAML(typ="safe").load(
        (golden.expected.parent / TOPOLOGY_YAML).read_text(encoding="utf-8")
    )
    for node in topology["nodes"]:
        for address in node["addresses"]:
            yield RealValue(ValueKind.NODE_ADDRESS, address)


def _list_keys_of_messages(details: Any) -> Iterator[RealValue]:
    """Return the keys that the nodes of the trace send to each other.

    The catalogue of the filter names the fields. The values come from the
    trace, and the filter has no part in that.
    """
    fields = set(RULES.fields[ValueKind.KEY])
    for detail in details:
        data = {source.id: source.data for source in detail.sources}
        for node in _walk((*detail.carrier, *detail.tree)):
            value = b""
            if node.field in fields and node.source is not None:
                start = node.offset or 0
                value = data[node.source][start : start + (node.length or 0)]
            elif node.field in RULES.member_paths:
                path, _, text = node.label.partition(": ")[2].partition(":")
                if RULES.find_member_kind(path) is ValueKind.KEY:
                    value = _read_hex(text)
            if len(value) >= KEY_BYTES and any(value):
                yield RealValue(ValueKind.KEY, value.hex())


def _read_hex(text: str) -> bytes:
    match = re.fullmatch(r'"?([0-9a-fA-F]+)"?', text.strip())
    return bytes.fromhex(match[1]) if match else b""


def _walk(nodes: tuple[DetailNode, ...]) -> Iterator[DetailNode]:
    for node in nodes:
        yield node
        yield from _walk(node.children or ())


def _has_lab_number(detail: MessageDetail) -> bool:
    """Look for the numbers of the lab without the code of the filter."""
    text = detail.to_json()
    for data in (text, *(source.data for source in detail.sources)):
        plain = data.hex()
        swapped = "".join(
            plain[i + 1] + plain[i] for i in range(0, len(plain), 2)
        )
        for number in LAB_NUMBERS:
            if number.encode() in data or number in plain or number in swapped:
                return True
    return False


def _list_files(directory: Path) -> list[Path]:
    return sorted(path for path in directory.rglob("*") if path.is_file())


def _list_published_files(run: GoldenRun) -> list[Path]:
    """Return what came from the trace. The content has no value of it."""
    return _list_files(run.publish / "evidence")


def _list_output_files(run: GoldenRun) -> list[Path]:
    """Return the manifest, the reports, the results, the packs and the log."""
    return [
        path
        for path in _list_files(run.data_dir)
        if path.relative_to(run.data_dir).parts[0] not in PLACES_WITH_KEYS
        and not path.is_relative_to(run.publish / "spec")
        and not path.is_relative_to(run.publish / "scenario")
    ]


def _hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _find_pattern(
    name: str, schemas: Mapping[str, tuple[str, str | None]]
) -> str | None:
    return next((item for item in schemas if fnmatch(name, item)), None)


def _build_validators(
    schemas: Mapping[str, tuple[str, str | None]],
) -> dict[str, Draft202012Validator]:
    validators = {}
    for pattern, (name, definition) in schemas.items():
        schema = json.loads((ROOT / f"schemas/{name}.json").read_bytes())
        if definition is not None:
            schema |= {"$ref": f"#/$defs/{definition}"}
        validators[pattern] = Draft202012Validator(schema)
    return validators


def _list_faults(validator: Draft202012Validator, path: Path) -> list[str]:
    # The message of the library can have a value of the trace.
    return [
        f"{path.name}: {error.json_path} breaks {error.validator}"
        for error in validator.iter_errors(json.loads(path.read_bytes()))
    ]
