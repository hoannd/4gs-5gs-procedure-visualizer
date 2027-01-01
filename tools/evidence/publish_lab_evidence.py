#!/usr/bin/env python3
"""Run the nine stages on the lab traces and publish their Evidence Packs.

`make lab-evidence` starts the tool in the image of the worker, with an empty
database and an empty evidence store. The tool only calls `psim`, so it shows
the commands that a person gives by hand.
"""

import argparse
import json
import os
import subprocess
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
from typing import Any, Final

from ruamel.yaml import YAML

from psim_core.model.vocabulary import ReviewCheck

TOOL_NAME: Final = "publish_lab_evidence.py"

_CAPTURE_POINT: Final = "core"
# What a handover sheet says when the trace has no key log.
_NO_KEY: Final = "none"
# The first `psim bind` of a build adds the build to the catalog. A second one
# that does the same at that moment fails, so only one runs at a time.
_BIND_LOCK: Final = Lock()


class EvidenceError(Exception):
    """A stage failed, or a lab trace has no usable files."""


def build_environment(data_dir: Path) -> dict[str, str]:
    """Return the environment of the commands, with their data directory."""
    return os.environ | {"PSIM_DATA_DIR": str(data_dir)}


def index_trace(golden: Path, data_dir: Path) -> str:
    """Run S1 to S4 on one lab trace and return its `manifest_id`.

    Raises:
        EvidenceError: The trace is not from the lab, or a stage failed.
    """
    sheet = load_yaml(golden / "handover.yaml")
    if sheet["source"] != "lab":
        raise EvidenceError(f"{golden} is not a lab trace")
    files = [
        f"{_CAPTURE_POINT}={golden / file['name']}" for file in sheet["files"]
    ]
    environment = build_environment(data_dir)
    trace_id = run_psim(environment, "ingest", "--trace-class=lab", *files)
    keys = _add_key_log(environment, trace_id, golden, sheet["keys"]["tls"])
    run_psim(environment, "probe", trace_id, *keys)
    # The map in the repository cannot know the ID of the trace.
    topology = data_dir / "topology" / f"{'-'.join(golden.parts[-2:])}.json"
    topology.parent.mkdir(parents=True, exist_ok=True)
    topology.write_text(
        json.dumps(load_yaml(golden / "topology.yaml") | {"trace": trace_id})
    )
    manifest_id = run_psim(
        environment,
        "decipher",
        f"--topology={topology}",
        f"--created-by={TOOL_NAME}",
        *keys,
    )
    run_psim(environment, "index", manifest_id)
    return manifest_id


def _add_key_log(
    environment: Mapping[str, str], trace_id: str, golden: Path, name: str
) -> tuple[str, ...]:
    """Store the TLS key log of the trace, and return the option for it."""
    if name == _NO_KEY:
        return ()
    key_id = run_psim(
        environment,
        "key",
        "add-tls",
        "--key-id=k-1",
        f"--added-by={TOOL_NAME}",
        trace_id,
        str(golden / "keys" / name),
    )
    return (f"--key={key_id}",)


def approve_trace(
    golden: Path,
    data_dir: Path,
    content_rev: str,
    approved_by: str,
    variant: str | None = None,
) -> str:
    """Run S1 to S8 on one lab trace, approve its pack and return `pack_id`.

    Args:
        golden: Directory of the trace, such as `test/golden/lab/4g/3a`.
        data_dir: Evidence store with the built content in `publish/`.
        content_rev: Build of the content whose steps get the messages.
        approved_by: Person who approves the pack.
        variant: Variant of the pack, such as `4g/3a`. None means the variant
            in the handover sheet.

    Raises:
        EvidenceError: A stage failed.
    """
    if variant is None:
        variant = load_yaml(golden / "handover.yaml")["variant"]
    environment = build_environment(data_dir)
    manifest_id = index_trace(golden, data_dir)
    correlation_rev = run_psim(environment, "correlate", manifest_id)
    instance_id = run_psim(
        environment, "detect", correlation_rev, f"--variant={variant}"
    )
    revision = f"--content-rev={content_rev}"
    with _BIND_LOCK:
        run_psim(environment, "bind", instance_id, revision)
    run_psim(environment, "detail", instance_id)
    run_psim(
        environment,
        "review",
        "submit",
        instance_id,
        revision,
        f"--by={TOOL_NAME}",
    )
    # The person who starts the tool answers all questions with yes.
    return run_psim(
        environment,
        "review",
        "approve",
        instance_id,
        revision,
        *(f"--check={check}" for check in ReviewCheck),
        f"--by={approved_by}",
    )


def publish_pack(
    pack_id: str, golden: Path, data_dir: Path, approved_by: str
) -> str:
    """Publish an approved pack and return its `pack_id`.

    Raises:
        EvidenceError: The stage failed.
    """
    # Several packs of one variant need names that a person can tell apart.
    label = f"--label={golden.parent.name}/{golden.name}"
    return run_psim(
        build_environment(data_dir),
        "publish",
        pack_id,
        label,
        f"--by={approved_by}",
    )


def run_psim(environment: Mapping[str, str], *arguments: str) -> str:
    """Run one command, show its notes, and return its answer.

    Raises:
        EvidenceError: The command failed.
    """
    result = subprocess.run(  # noqa: S603 - fixed program, no shell
        [sys.executable, "-m", "psim_cli", *arguments],
        env=environment,
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    answer = result.stdout.strip()
    sys.stderr.write(f"psim {arguments[0]}: {answer}\n")
    if result.returncode != 0:
        raise EvidenceError(f"psim {arguments[0]} failed")
    return answer


def load_yaml(path: Path) -> Any:
    """Read a YAML file."""
    return YAML(typ="safe").load(path.read_text(encoding="utf-8"))


def run(argv: Sequence[str]) -> int:
    """Publish one pack for each trace. Return 0, or 1 on an error."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument(
        "traces",
        nargs="+",
        metavar="DIRECTORY[=VARIANT]",
        help="Trace, and the variant to publish when the trace has several.",
    )
    parser.add_argument(
        "--processes",
        type=int,
        default=1,
        help="Traces to read at the same time.",
    )
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--content-rev", required=True)
    parser.add_argument("--approved-by", required=True)
    args = parser.parse_args(argv)
    try:
        run_psim(os.environ, "database", "migrate")
        traces = [
            (Path(directory), variant or None)
            for directory, _, variant in (
                trace.partition("=") for trace in args.traces
            )
        ]

        def approve(trace: tuple[Path, str | None]) -> str:
            golden, variant = trace
            return approve_trace(
                golden,
                args.data_dir,
                args.content_rev,
                args.approved_by,
                variant,
            )

        with ThreadPoolExecutor(args.processes) as pool:
            packs = list(pool.map(approve, traces))
        # The first pack of a variant is its default, so the order matters.
        for (golden, _), pack_id in zip(traces, packs, strict=True):
            published = publish_pack(
                pack_id, golden, args.data_dir, args.approved_by
            )
            sys.stdout.write(f"{published}\n")
    except (EvidenceError, OSError, KeyError) as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
