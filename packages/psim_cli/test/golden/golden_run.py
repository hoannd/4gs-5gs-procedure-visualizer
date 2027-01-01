"""Run the pipeline on one golden trace, and compare it with `expected/`.

Table G3-4 of the SAD has the levels of the comparison. This module has the
levels 1 and 2, and `golden_evidence.py` has the others.
"""

import json
import logging
import re
import shutil
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

from ruamel.yaml import YAML
from typer.testing import CliRunner

from psim_adapters.duckdb_messages_adapter import DuckDBMessagesAdapter
from psim_adapters.duckdb_timelines_adapter import DuckDBTimelinesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.json_logging import JSONFormatter
from psim_adapters.pipeline_factory import PSEUDONYMS_DIRECTORY
from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.test.database.temporary_database import create_database
from psim_adapters.wireshark.programs import open_program
from psim_cli.main import app
from psim_core.decoding.message_ends import UE_NODE
from psim_core.detection.usecases.rank_instances_use_case import (
    InstanceOverview,
    RankInstancesUseCase,
)
from psim_core.model import (
    Binding,
    BindingsDocument,
    DecodeManifest,
    EvidenceIndex,
    EvidencePack,
    MessageDetail,
    MessageRecord,
    ProcedureInstance,
)
from psim_core.model.artifact_paths import (
    BINDINGS_FILE,
    DECODE_REPORT_FILE,
    EVIDENCE_INDEX_PATH,
    MANIFEST_FILE,
    PACK_FILE,
    get_manifest_directory,
    get_message_detail_path,
    get_published_pack_directory,
)
from psim_core.model.run_records import DecodeReport
from psim_core.model.timeline import TimelineEntry
from psim_core.model.vocabulary import CipherState, ReviewCheck
from psim_core.publication.binding_set import find_steps_to_confirm

GOLDEN: Final = Path(__file__).resolve().parents[4] / "test/golden"
# A fixed name, so that the pack does not depend on the commit.
CONTENT_REV: Final = "c0ffee123456"
# With a fixed secret, the false values are the same in each run. The program
# has no option for the secret (ADR-PSIM-054).
_PSEUDONYM_SECRET: Final = bytes(range(32))
# The same ID in each run, because the Decode Manifest has it.
_KEY_ID: Final = "k-1"
LEVEL_OF_CONTEXTS: Final = 3
LEVEL_OF_INSTANCES: Final = 4
INDEX_FILE: Final = "message-index.jsonl"
LOG_FILE: Final = "commands.log"
DETAIL_DIRECTORY: Final = "message-detail"
_KEY_LABEL: Final = re.compile(r"^(SecurityKey): [0-9a-f]+")
_NAME_SEPARATOR: Final = ","
_NOTE: Final = " ("
# A checklist writes the name of the UE for a person, such as "UE 2".
_UE_NAME: Final = re.compile(r"UE( [0-9]+)?")
# The person read this message with the key, which the pipeline does not have.
CIPHERED_NOTE: Final = " (ciphered)"
# What level 1 compares: the fields that table G3-4 names, and those that
# the stages S5 to S7 read too.
_INDEX_FIELDS: Final = (
    "msg_type",
    "src_node",
    "dst_node",
    "interface",
    "kind",
    "ids",
    "txn",
    "cause",
    "cause_class",
    "attrs",
    "cipher_state",
    "decode_quality",
    "flags",
)
# Few messages are there twice or are ciphered, so only these have the fields.
_RARE_FIELDS: Final = ("cipher_reason", "dup_of", "retrans_of")


@dataclass(frozen=True, slots=True)
class Evidence:
    """What the stages S7 to S9 made for the variant of the checklist."""

    instance_id: str
    pack: EvidencePack
    bindings: BindingsDocument
    index: EvidenceIndex


@dataclass(frozen=True, slots=True)
class GoldenRun:
    """What the pipeline made of one golden trace."""

    checklist: Any
    records: Mapping[str, MessageRecord]
    # Time of each frame of the checklist, in nanoseconds.
    frame_times: Mapping[int, int]
    details: Mapping[str, MessageDetail]
    # Result of S5.
    timeline: Sequence[TimelineEntry]
    # Result of S6. None when the variant has no signature yet.
    instances: Sequence[ProcedureInstance] | None
    # Result of S7 for each variant that the test asks for.
    bindings: Mapping[str, Sequence[Binding]]
    # Kind of the input, for all traces, and the order of the instances.
    overview: InstanceOverview
    # Results of S7 to S9: one for a trace of one case, and one for each
    # procedure of a long trace. Empty when these stages did not run.
    evidence: Sequence[Evidence]
    decode_report: DecodeReport
    # Files of the vault: the input and the output of S3.
    merged: Path
    derived: Path
    # Settings of the commands of this run.
    environment: Mapping[str, str]
    # All answers and notes of the commands, and the log with each level.
    log: str

    @property
    def data_dir(self) -> Path:
        """Directory of all results."""
        return Path(self.environment["PSIM_DATA_DIR"])

    @property
    def publish(self) -> Path:
        """What the viewers can read."""
        return self.data_dir / "publish"

    @property
    def is_long(self) -> bool:
        """Tell whether the trace has several procedures to compare."""
        return _is_long(self.checklist)

    def list_messages(self) -> list[Mapping[str, Any]]:
        """Return each message of the checklist, in its order."""
        return _list_messages(self.checklist)

    def list_procedures(self) -> list[Mapping[str, Any]]:
        """Return each procedure of the checklist, with its UE if named."""
        return _list_procedures(self.checklist)

    def find_records(self, frame: int) -> list[MessageRecord]:
        """Return the messages of a frame of the original file.

        S1 drops the user plane, so a frame has another number afterwards.
        """
        return [
            record
            for record in self.records.values()
            if record.ts == self.frame_times[frame]
        ]

    def find_message(self, message: Mapping[str, Any]) -> MessageRecord:
        """Return the record of one message of the checklist."""
        (record,) = self.find_messages(message)
        return record

    def find_messages(self, message: Mapping[str, Any]) -> list[MessageRecord]:
        """Return the records that one message of the checklist can be.

        One frame can have a message inside another one, so the name and the
        two ends decide. After a comma, or in brackets, the name has words for
        a person. A frame of SCTP can also have one such message for each of
        several UEs, and the checklist does not say which one it means. The
        same is true for several ciphered messages in a frame.
        """
        is_ciphered = message["message"].endswith(CIPHERED_NOTE)
        name, separator, _ = message["message"].partition(_NAME_SEPARATOR)
        name = name.partition(_NOTE)[0]
        ends = tuple(
            UE_NODE if _UE_NAME.fullmatch(message[end]) else message[end]
            for end in ("from", "to")
        )
        found = {
            record.key: record
            for record in self.find_records(message["frame"])
            if (record.src_node, record.dst_node) == ends
            and record.msg_name is not None
            and (
                record.cipher_state is CipherState.CIPHERED
                if is_ciphered
                else record.msg_name.startswith(name)
                if separator
                # The standard name can end with a note in brackets.
                else record.msg_name.partition(_NOTE)[0] == name
            )
        }
        # NAS-5GS can repeat a whole message in a container of itself. The
        # checklist names the outer one.
        return [
            record
            for record in found.values()
            if record.parent_key not in found
        ]


def run_pipeline(  # noqa: PLR0913 - each has a normal value
    golden: Path,
    data_dir: Path,
    server_url: str,
    *,
    last_level: int,
    trace: Path | None = None,
    bound_variants: Sequence[str] = (),
    content: Path | None = None,
    key_log: Path | None = None,
) -> Iterator[GoldenRun]:
    """Yield the result of the stages that the levels of table G3-4 need.

    Args:
        golden: Directory of the trace and its checklist.
        data_dir: Empty directory for the results.
        server_url: PostgreSQL server for the database of this run.
        last_level: 3 when the variant has no signature yet, so S7 and S9 do
            not run, and S6 gives only the kind of the input. 4 for the
            instances of S6 too, and 6 for all nine stages.
        trace: Another file than that of the checklist, such as a part of it.
        bound_variants: Variants for S7. No person approves their bindings.
        content: Result of `build_content`, which level 5 and S7 need.
        key_log: Secrets of the TLS connections of the trace.
    """
    checklist = _load_yaml(golden / "checklist.yaml")
    trace = trace or golden / checklist["trace"]
    for url in create_database(server_url):
        migrate_database(url)
        environment = {
            "PSIM_DATA_DIR": str(data_dir),
            "PSIM_DATABASE_URL": url,
            "PSIM_IMAGE": "test",
        }
        trace_id = run_psim(
            environment, "ingest", "--trace-class=lab", f"core={trace}"
        )
        _store_secret(data_dir, trace_id)
        keys_of_trace = []
        if key_log is not None:
            run_psim(
                environment,
                "key",
                "add-tls",
                trace_id,
                str(key_log),
                f"--key-id={_KEY_ID}",
                "--added-by=custodian01",
            )
            keys_of_trace.append(f"--key={_KEY_ID}")
        run_psim(environment, "probe", trace_id, *keys_of_trace)
        topology = data_dir / "topology.json"
        topology.write_text(
            json.dumps(
                _load_yaml(golden / "topology.yaml") | {"trace": trace_id}
            )
        )
        manifest_id = run_psim(
            environment,
            "decipher",
            f"--topology={topology}",
            "--created-by=custodian01",
            *keys_of_trace,
        )
        run_psim(environment, "index", manifest_id)
        manifest = DecodeManifest.from_json(
            (
                data_dir
                / get_manifest_directory(trace_id, manifest_id)
                / MANIFEST_FILE
            ).read_bytes()
        )
        records = {
            record.key: record
            for record in DuckDBMessagesAdapter(
                FilesystemArtifactsAdapter(data_dir)
            ).retrieve(manifest)
        }
        times = _read_frame_times(trace, checklist)
        keys = [
            key
            for key, record in records.items()
            if record.ts in times.values()
        ]
        correlation_rev = run_psim(environment, "correlate", manifest_id)
        timeline = list(
            DuckDBTimelinesAdapter(
                FilesystemArtifactsAdapter(data_dir)
            ).retrieve(manifest, correlation_rev)
        )
        detection_rev = run_psim(environment, "detect", correlation_rev)
        if last_level > LEVEL_OF_INSTANCES or bound_variants:
            assert content is not None
            _copy_content(content, data_dir)
        instances = None
        evidence = []
        if last_level > LEVEL_OF_CONTEXTS:
            instances = _read_instances(environment, detection_rev)
        if instances is not None and last_level > LEVEL_OF_INSTANCES:
            targets = (
                [
                    item.instance_id
                    for item in _list_targets(instances, data_dir)
                ]
                if _is_long(checklist)
                else [
                    run_psim(
                        environment,
                        "detect",
                        correlation_rev,
                        f"--variant={checklist['procedure']['variant']}",
                    )
                ]
            )
            evidence = [
                _run_evidence_stages(
                    environment, target, has_weak_steps=_is_long(checklist)
                )
                for target in targets
            ]
        # The pack has only the messages of its steps.
        run_psim(
            environment,
            "detail",
            manifest_id,
            *(f"--key={key}" for key in keys),
        )
        bindings = {
            variant: _bind_variant(environment, correlation_rev, variant)
            for variant in bound_variants
        }
        details = {
            key: MessageDetail.from_json(
                (
                    data_dir
                    / get_message_detail_path(trace_id, manifest_id, key)
                ).read_bytes()
            )
            for key in keys
        }
        directory = data_dir / get_manifest_directory(trace_id, manifest_id)
        vault = FilesystemTracesAdapter(data_dir / "vault")
        yield GoldenRun(
            checklist,
            records,
            times,
            details,
            timeline,
            instances,
            bindings,
            _read_overview(environment, data_dir, detection_rev),
            evidence,
            DecodeReport.from_json(
                (directory / DECODE_REPORT_FILE).read_bytes()
            ),
            vault.retrieve(trace_id),
            vault.retrieve_derived(trace_id, manifest_id),
            environment,
            _get_log_path(environment).read_text(encoding="utf-8"),
        )


def build_content(data_dir: Path) -> None:
    """Build `content/` into an empty directory, for all the traces.

    The content is the same for each trace, and one build takes longer than
    the nine stages (ADR-PSIM-070, section 5).
    """
    for part in ("scenario", "spec"):
        run_psim(
            {"PSIM_DATA_DIR": str(data_dir)},
            part,
            "build",
            f"--content-rev={CONTENT_REV}",
            f"--content-dir={GOLDEN.parents[1] / 'content'}",
        )


def _copy_content(content: Path, data_dir: Path) -> None:
    """Give a run its own copy of the content, and the log of the build."""
    shutil.copytree(
        content / "publish", data_dir / "publish", dirs_exist_ok=True
    )
    with (data_dir / LOG_FILE).open("a", encoding="utf-8") as log:
        log.write((content / LOG_FILE).read_text(encoding="utf-8"))


def _store_secret(data_dir: Path, trace_id: str) -> None:
    name = f"{trace_id.removeprefix('sha256:')}.secret"
    path = data_dir / PSEUDONYMS_DIRECTORY / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_PSEUDONYM_SECRET)


def _get_log_path(environment: Mapping[str, str]) -> Path:
    return Path(environment["PSIM_DATA_DIR"]) / LOG_FILE


def _bind_variant(
    environment: Mapping[str, str], correlation_rev: str, variant: str
) -> Sequence[Binding]:
    instance_id = run_psim(
        environment, "detect", correlation_rev, f"--variant={variant}"
    )
    run_psim(environment, "bind", instance_id, f"--content-rev={CONTENT_REV}")
    return _read_bindings(environment, instance_id)


def _read_bindings(
    environment: Mapping[str, str], instance_id: str
) -> Sequence[Binding]:
    engine = build_engine(environment["PSIM_DATABASE_URL"])
    try:
        entries = PostgresCatalogEntriesAdapter(engine)
        return entries.retrieve_bindings(instance_id, CONTENT_REV)
    finally:
        engine.dispose()


def _run_evidence_stages(
    environment: Mapping[str, str], instance_id: str, *, has_weak_steps: bool
) -> Evidence:
    """Run S7 to S9 for one instance.

    With `has_weak_steps`, the reviewer confirms each step with a weak
    binding. Without it, such a step stops the run.
    """
    revision = f"--content-rev={CONTENT_REV}"
    run_psim(environment, "bind", instance_id, revision)
    weak_steps = (
        find_steps_to_confirm(_read_bindings(environment, instance_id))
        if has_weak_steps
        else ()
    )
    run_psim(environment, "detail", instance_id)
    run_psim(
        environment,
        "review",
        "submit",
        instance_id,
        revision,
        "--by=custodian01",
    )
    pack_id = run_psim(
        environment,
        "review",
        "approve",
        instance_id,
        revision,
        *(f"--check={check}" for check in ReviewCheck),
        *(f"--confirm={step}" for step in weak_steps),
        "--by=reviewer02",
    )
    run_psim(environment, "publish", pack_id, "--by=reviewer02")
    data_dir = Path(environment["PSIM_DATA_DIR"])
    pack = data_dir / get_published_pack_directory(pack_id)
    return Evidence(
        instance_id=instance_id,
        pack=EvidencePack.from_json((pack / PACK_FILE).read_bytes()),
        bindings=BindingsDocument.from_json(
            (pack / BINDINGS_FILE).read_bytes()
        ),
        index=EvidenceIndex.from_json(
            (data_dir / EVIDENCE_INDEX_PATH).read_bytes()
        ),
    )


def _read_instances(
    environment: Mapping[str, str], detection_rev: str
) -> Sequence[ProcedureInstance]:
    engine = build_engine(environment["PSIM_DATABASE_URL"])
    try:
        entries = PostgresCatalogEntriesAdapter(engine)
        return entries.retrieve_instances(detection_rev)
    finally:
        engine.dispose()


def _read_overview(
    environment: Mapping[str, str], data_dir: Path, detection_rev: str
) -> InstanceOverview:
    artifacts = FilesystemArtifactsAdapter(data_dir)
    engine = build_engine(environment["PSIM_DATABASE_URL"])
    try:
        return RankInstancesUseCase(
            DuckDBMessagesAdapter(artifacts),
            FilesystemContentAdapter(data_dir),
            PostgresCatalogEntriesAdapter(engine),
        ).execute(detection_rev)
    finally:
        engine.dispose()


def run_psim(environment: Mapping[str, str], *arguments: str) -> str:
    """Run one command, keep what it says, and return its answer."""
    path = _get_log_path(environment)
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(path, encoding="utf-8")
    handler.setFormatter(JSONFormatter())
    root = logging.getLogger()
    level = root.level
    root.addHandler(handler)
    root.setLevel(logging.DEBUG)
    try:
        result = CliRunner().invoke(app, arguments, env=environment)
    finally:
        root.setLevel(level)
        root.removeHandler(handler)
        handler.close()
    with path.open("a", encoding="utf-8") as file:
        file.write(f"psim {arguments[0]}\n{result.output}")
    assert result.exit_code == 0, (arguments, result.output, result.exception)
    return result.stdout.strip()


def _load_yaml(path: Path) -> Any:
    return YAML(typ="safe").load(path.read_text(encoding="utf-8"))


def _list_messages(checklist: Any) -> list[Mapping[str, Any]]:
    return [
        message
        for procedure in _list_procedures(checklist)
        for message in procedure["messages"]
    ]


def _is_long(checklist: Any) -> bool:
    return "procedures" in checklist


def _list_targets(
    instances: Sequence[ProcedureInstance], data_dir: Path
) -> list[ProcedureInstance]:
    """Return the procedures of a long trace that have a screen.

    A part of another procedure has no pack of its own.
    """
    screens = data_dir / "publish/scenario" / CONTENT_REV
    return [
        item
        for item in instances
        if item.parent is None
        and (screens / f"{item.variant_key}.json").exists()
    ]


def _list_procedures(checklist: Any) -> list[Mapping[str, Any]]:
    # A long trace has a list of procedures.
    return checklist.get("procedures") or [checklist["procedure"]]


def _read_frame_times(trace: Path, checklist: Any) -> dict[int, int]:
    numbers = {message["frame"] for message in _list_messages(checklist)}
    command = ["tshark", "-n", "-r", str(trace), "-T", "fields"]
    command += ["-e", "frame.number", "-e", "frame.time_epoch"]
    times = {}
    with open_program(command) as lines:
        for line in lines:
            number, time = line.split()
            if int(number) in numbers:
                seconds, _, fraction = time.partition(".")
                times[int(number)] = int(seconds + fraction.ljust(9, "0"))
    return times


def build_index_lines(records: Mapping[str, MessageRecord]) -> dict[str, Any]:
    """Return what level 1 compares, by message key."""
    lines = {}
    for key, record in records.items():
        document = record.model_dump(mode="json")
        lines[key] = {
            "key": key,
            "parent": record.parent_key,
            **{name: document[name] for name in _INDEX_FIELDS},
            **{
                name: document[name]
                for name in _RARE_FIELDS
                if document.get(name) is not None
            },
        }
    return lines


def write_expected(run: GoldenRun, expected: Path) -> None:
    """Write the files of this run in the place of the expected files."""
    directory = expected / DETAIL_DIRECTORY
    directory.mkdir(parents=True, exist_ok=True)
    lines = build_index_lines(run.records).values()
    (expected / INDEX_FILE).write_text(
        "".join(
            json.dumps(line, ensure_ascii=False, sort_keys=False) + "\n"
            for line in lines
        ),
        encoding="utf-8",
    )
    for file in directory.glob("*.json"):
        file.unlink()
    for key, detail in build_details(run).items():
        text = json.dumps(detail, ensure_ascii=False, indent=1)
        (directory / f"{key}.json").write_text(text + "\n", encoding="utf-8")


def read_expected_index(expected: Path) -> dict[str, Any]:
    """Return the lines of the expected Message Index, by message key."""
    text = (expected / INDEX_FILE).read_text(encoding="utf-8")
    return {line["key"]: line for line in map(json.loads, text.splitlines())}


def build_details(run: GoldenRun) -> dict[str, Any]:
    """Return the details of a run as the expected files keep them."""
    return {
        key: mask_key_labels(detail.model_dump(mode="json"))
        for key, detail in run.details.items()
    }


def mask_key_labels(value: Any) -> Any:
    """Replace the value of a security key in the words of the dissector.

    The key comes from a test SIM of the lab, and the bytes of the message
    still hold it. The text of a key looks like a real secret to the secret
    scan, so the repository does not keep it as text.
    """
    if isinstance(value, dict):
        return {
            k: _KEY_LABEL.sub(r"\1: <masked>", v)
            if k == "label" and isinstance(v, str)
            else mask_key_labels(v)
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [mask_key_labels(item) for item in value]
    return value


def read_expected_details(expected: Path) -> dict[str, Any]:
    """Return the expected message details, by message key."""
    return {
        path.stem: json.loads(path.read_text(encoding="utf-8"))
        for path in (expected / DETAIL_DIRECTORY).glob("*.json")
    }


def list_labels(detail: Any) -> list[str]:
    """Return the words of the dissector, in the order of the tree."""
    return [node["label"] for node in _walk(detail["carrier"] + detail["tree"])]


def _walk(nodes: Sequence[Any]) -> Iterator[Any]:
    for node in nodes:
        yield node
        yield from _walk(node.get("children", ()))


def list_field_names(detail: Any) -> set[str]:
    """Return the names of the fields in the tree of a message."""
    return {node["field"] for node in _walk(detail["tree"]) if node["field"]}


def drop_labels(value: Any) -> Any:
    """Return a message detail without the words of the dissector.

    The bytes of a node hold its value. Its label repeats that value in the
    words of one version of the dissector (table G3-4, level 2).
    """
    if isinstance(value, dict):
        return {k: drop_labels(v) for k, v in value.items() if k != "label"}
    if isinstance(value, list):
        return [drop_labels(item) for item in value]
    return value
