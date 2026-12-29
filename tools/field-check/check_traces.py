#!/usr/bin/env python3
"""Check the lab traces of test/golden with the pinned Wireshark.

For each trace, the tool compares the handover sheet and the checklist with
their JSON Schema, the hash with the file, and the checklist with the fields
that tshark reads.
"""

import argparse
import hashlib
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

from jsonschema import Draft202012Validator
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

from wireshark_image import (
    WORK_DIR,
    FieldCheckError,
    Finding,
    WiresharkImage,
    write_report,
)

TOOL_NAME: Final = "check_traces.py"

HANDOVER_FILE: Final = "handover.yaml"
CHECKLIST_FILE: Final = "checklist.yaml"
# One directory for each variant, and one for each trace with several of them.
LAB_DIRECTORY: Final = "lab"
LONG_DIRECTORY: Final = "long"
KEY_DIRECTORY: Final = "keys"
NO_KEY: Final = "none"
# The sheet says that the lab does not cipher the NAS. Only then may tshark
# read the NAS behind a header that says "ciphered".
NULL_CIPHER_PREFERENCES: Final[Mapping[str, Sequence[str]]] = {
    "EEA0": ("nas-eps.null_decipher:TRUE",),
    "NEA0": ("nas-5gs.null_decipher:TRUE",),
}
# A larger trace does not go into Git (IMP-PSIM-001, section 9.7).
MAX_TRACE_BYTES: Final = 5_000_000

_SEPARATOR: Final = "\t"
_AGGREGATOR: Final = "\x1f"

type Document = dict[str, Any]
type Rows = dict[int, tuple[list[str], ...]]


def load_document(path: Path, schema_path: Path) -> Document:
    """Read a YAML file and compare it with its JSON Schema.

    Raises:
        FieldCheckError: The file is missing, is not YAML, or breaks the
            schema.
    """
    try:
        document = YAML(typ="safe").load(path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except (OSError, YAMLError, json.JSONDecodeError) as err:
        raise FieldCheckError(f"cannot read {path}: {err}") from err
    errors = [
        f"{error.json_path}: {error.message}"
        for error in Draft202012Validator(schema).iter_errors(document)
    ]
    if errors:
        raise FieldCheckError(f"{path}: {'; '.join(sorted(errors))}")
    result: Document = document
    return result


def check_handover(
    directory: Path, handover: Document, variants: Sequence[str]
) -> list[Finding]:
    """Compare the handover sheet with the files beside it.

    Args:
        directory: Directory of the trace. In `lab/`, its name is a variant.
        handover: The sheet.
        variants: The variants of the checklist, in the order of time.
    """
    variant = "/".join(directory.parts[-2:])
    is_long = directory.parts[-3] == LONG_DIRECTORY
    findings = [
        Finding(
            f"{variant} variant",
            _join(variants if is_long else [variant]),
            _join(handover.get("variants") or [handover["variant"]]),
        ),
        # A real trace never goes into the repository.
        Finding(f"{variant} source", "lab", handover["source"]),
    ]
    names = [handover["topology"]]
    names += [
        f"{KEY_DIRECTORY}/{name}"
        for name in handover["keys"].values()
        if name != NO_KEY
    ]
    findings += [
        Finding(f"{variant} {name}", "present", _describe(directory / name))
        for name in names
    ]
    listed = {file["name"]: file["source_sha256"] for file in handover["files"]}
    found = {path.name for path in directory.glob("*.pcap*")}
    findings.append(
        Finding(
            f"{variant} trace files",
            _join(sorted(listed)),
            _join(sorted(found)),
        )
    )
    for name in sorted(listed.keys() & found):
        content = (directory / name).read_bytes()
        size = "small" if len(content) < MAX_TRACE_BYTES else "too large"
        findings += [
            Finding(
                f"{variant} {name} sha256",
                listed[name],
                hashlib.sha256(content).hexdigest(),
            ),
            Finding(f"{variant} {name} size", "small", size),
        ]
    return findings


def _describe(path: Path) -> str:
    return "present" if path.is_file() else "missing"


def _join(values: Sequence[str]) -> str:
    return ", ".join(values) or "none"


@dataclass(frozen=True, slots=True)
class TraceReader:
    """Read fields of one trace with the tshark of the image."""

    image: WiresharkImage
    directory: Path
    trace: str
    sbi_port: int | None
    # Preferences of tshark, such as "nas-eps.null_decipher:TRUE".
    preferences: Sequence[str] = ()
    # Path from the directory of the trace. The SBI uses TLS only with it.
    key_log: str | None = None

    def read_fields(self, fields: Sequence[str], display_filter: str) -> Rows:
        """Return the values of the fields, by frame number.

        Raises:
            FieldCheckError: tshark cannot read the trace or a field.
        """
        command = ["tshark", "-n", "-r", f"{WORK_DIR}/{self.trace}"]
        if self.sbi_port is not None:
            protocol = "http2" if self.key_log is None else "tls"
            command += ["-d", f"tcp.port=={self.sbi_port},{protocol}"]
        if self.key_log is not None:
            path = f"{WORK_DIR}/{self.key_log}"
            command += ["-o", f"tls.keylog_file:{path}"]
        for preference in self.preferences:
            command += ["-o", preference]
        if display_filter:
            command += ["-Y", display_filter]
        command += ["-T", "fields", "-E", "occurrence=a"]
        command += ["-E", f"separator={_SEPARATOR}"]
        command += ["-E", f"aggregator={_AGGREGATOR}"]
        for field in ("frame.number", *fields):
            command += ["-e", field]
        output = self.image.read(command, files=self.directory)
        rows: Rows = {}
        for line in output.splitlines():
            number, *values = line.split(_SEPARATOR)
            rows[int(number)] = tuple(
                value.split(_AGGREGATOR) if value else [] for value in values
            )
        return rows


def check_checklist(checklist: Document, reader: TraceReader) -> list[Finding]:
    """Compare the checklist with the fields that tshark reads."""
    trace = checklist["trace"]
    frames = reader.read_fields([], "")
    findings = [
        Finding(f"{trace} frames", str(checklist["frames"]), str(len(frames)))
    ]
    for protocol, want in checklist["protocols"].items():
        rows = reader.read_fields([want["count_field"]], protocol)
        counts = {
            number: len(values[0])
            for number, values in rows.items()
            if values[0]
        }
        findings.append(
            Finding(
                f"{trace} {protocol}",
                _describe_counts(
                    want["frames"],
                    want["pdus"],
                    {int(key): value for key, value in want["several"].items()},
                ),
                _describe_counts(
                    len(counts),
                    sum(counts.values()),
                    {key: value for key, value in counts.items() if value > 1},
                ),
            )
        )
    messages = [
        message
        for procedure in _list_procedures(checklist)
        for message in procedure["messages"]
    ]
    return findings + _check_messages(trace, messages, reader)


def _list_procedures(checklist: Document) -> list[Document]:
    procedures: list[Document] = checklist.get("procedures") or [
        checklist["procedure"]
    ]
    return procedures


def _describe_counts(frames: int, pdus: int, several: Mapping[int, int]) -> str:
    details = _join([f"{key}:{several[key]}" for key in sorted(several)])
    return f"{frames} frames, {pdus} PDUs, several in {details}"


def _check_messages(
    trace: str, messages: Sequence[Document], reader: TraceReader
) -> list[Finding]:
    # One run of tshark for all messages: each run reads the whole trace.
    fields = sorted({name for item in messages for name in item["fields"]})
    numbers = sorted({item["frame"] for item in messages})
    rows = reader.read_fields(
        fields, f"frame.number in {{{', '.join(map(str, numbers))}}}"
    )
    findings = []
    for message in messages:
        number = message["frame"]
        values = dict(zip(fields, rows.get(number, ()), strict=False))
        findings += [
            Finding(
                f"{trace} {message['step']} frame {number} {name}",
                _join(want),
                _join(values.get(name, [])),
            )
            for name, want in message["fields"].items()
        ]
    return findings


def check_directory(
    directory: Path, schemas: Path, image: WiresharkImage | None
) -> list[Finding]:
    """Check one trace. Without an image, leave out the part with tshark.

    Raises:
        FieldCheckError: A file breaks its schema, or tshark failed.
    """
    handover = load_document(
        directory / HANDOVER_FILE, schemas / "handover-1.json"
    )
    checklist = load_document(
        directory / CHECKLIST_FILE, schemas / "checklist-1.json"
    )
    procedures = _list_procedures(checklist)
    variants = [item["variant"] for item in procedures]
    findings = check_handover(directory, handover, variants)
    # Each UE of the sheet has a procedure, and no other UE has one.
    named = {item["ue"] for item in procedures if "ue" in item}
    listed = {item["name"] for item in handover.get("subscribers", [])}
    if named or listed:
        findings.append(
            Finding(
                f"{checklist['trace']} UEs",
                _join(sorted(listed)),
                _join(sorted(named)),
            )
        )
    names = [file["name"] for file in handover["files"]]
    is_listed = "listed" if checklist["trace"] in names else "unknown"
    findings.append(Finding(f"{checklist['trace']} name", "listed", is_listed))
    if image is not None and all(finding.is_ok for finding in findings):
        key_log = handover["keys"]["tls"]
        reader = TraceReader(
            image,
            directory,
            checklist["trace"],
            handover["ports"]["sbi"],
            NULL_CIPHER_PREFERENCES.get(
                handover["nas_algorithms"]["ciphering"], ()
            ),
            None if key_log == NO_KEY else f"{KEY_DIRECTORY}/{key_log}",
        )
        findings += check_checklist(checklist, reader)
    return findings


def check_golden(golden: Path, image: WiresharkImage | None) -> list[Finding]:
    """Check each lab trace of the directory test/golden.

    Raises:
        FieldCheckError: There is no trace, or a check cannot run.
    """
    directories = [
        path.parent
        for name in (LAB_DIRECTORY, LONG_DIRECTORY)
        for path in sorted(golden.glob(f"{name}/*/*/{HANDOVER_FILE}"))
    ]
    if not directories:
        raise FieldCheckError(f"no trace in {golden}")
    return [
        finding
        for directory in directories
        for finding in check_directory(directory, golden / "schemas", image)
    ]


def run(argv: list[str]) -> int:
    """Print the findings, return 0 when all agree and 1 when not."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--image", required=True)
    parser.add_argument("--golden", type=Path, required=True)
    options = parser.parse_args(argv)
    golden: Path = options.golden.resolve()
    try:
        findings = check_golden(golden, WiresharkImage(options.image))
    except FieldCheckError as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    return write_report(TOOL_NAME, findings)


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
