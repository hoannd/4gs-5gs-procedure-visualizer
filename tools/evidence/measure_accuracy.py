#!/usr/bin/env python3
"""Compare what the pipeline finds with the labels of the traces.

`make accuracy` runs the stages S1 to S7 on each trace that has a file
`labels.yaml`, writes a file `result.json` for each, and prints the
measurements of SAD-PSIM-001, table G3-5. With --trace, it measures only the
directories that the option names. With --results, the tool only compares: each
directory there has a `labels.yaml` and a `result.json`.
"""

import argparse
import json
import sys
from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path, PurePosixPath
from typing import Any, Final

from accuracy_labels import LABELS_FILE, Labels, LabelsError, read_labels
from accuracy_metrics import (
    GROUPS,
    Accuracy,
    Margin,
    Measurement,
    Result,
    Trial,
)
from psim_adapters.duckdb_messages_adapter import DuckDBMessagesAdapter
from psim_adapters.duckdb_timelines_adapter import DuckDBTimelinesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.pipeline_factory import open_catalog
from psim_adapters.wireshark.programs import open_program
from psim_core.binding.trial_binding import TrialStep
from psim_core.model import MessageRecord, ProcedureInstance
from psim_core.model.errors import PsimError
from psim_core.model.link_rules import LinkStrength
from psim_core.model.scenario import BuiltVariant, MessageStep
from publish_lab_evidence import (
    EvidenceError,
    build_environment,
    index_trace,
    run_psim,
)

TOOL_NAME: Final = "measure_accuracy.py"
RESULT_FILE: Final = "result.json"
_SCHEMA: Final = Path("schemas/labels-1.json")
_NANOSECOND_DIGITS: Final = 9
# Rows of table G3-5 whose data does not exist yet.
_LATER: Final = (
    ("binding", "positional bindings that a reviewer kept", "audit events"),
    ("binding", "overrides in one pack", "audit events"),
    ("deviation", "false deviations", "the deviation engine, R2"),
)


def run_pipeline(
    golden: Path, labels: Labels, data_dir: Path, content_rev: str
) -> dict[str, Any]:
    """Run S1 to S7 on one trace, and return the content of `result.json`.

    Messages have the frame number of the original file, as in the labels.

    Raises:
        EvidenceError: A stage failed.
    """
    environment = build_environment(data_dir)
    manifest_id = index_trace(golden, data_dir)
    correlation_rev = run_psim(environment, "correlate", manifest_id)
    detection_rev = run_psim(environment, "detect", correlation_rev)
    variants = {item.variant for item in labels.procedures if item.steps}
    artifacts = FilesystemArtifactsAdapter(data_dir)
    optional = _list_optional_steps(data_dir, content_rev, variants)
    with open_catalog() as entries:
        manifest = entries.retrieve_manifest(manifest_id)
        names = _name_messages(
            list(DuckDBMessagesAdapter(artifacts).retrieve(manifest)),
            _read_frame_times(golden / labels.trace),
        )
        timeline = list(
            DuckDBTimelinesAdapter(artifacts).retrieve(
                manifest, correlation_rev
            )
        )
        instances = []
        for instance in entries.retrieve_instances(detection_rev):
            bindings = []
            if instance.variant_key in variants:
                revision = f"--content-rev={content_rev}"
                run_psim(environment, "bind", instance.instance_id, revision)
                bindings = [
                    {
                        "step": item.step_id.removeprefix(
                            f"{instance.variant_key}/"
                        ),
                        "method": item.method.value,
                        "messages": [names[key] for key in item.message_keys],
                        "state": item.state.value,
                        "reason": item.reason,
                        "is_optional": item.step_id in optional,
                    }
                    for item in entries.retrieve_bindings(
                        instance.instance_id, content_rev
                    )
                ]
            instances.append(_describe_instance(instance, names, bindings))
    return {
        "contexts": {
            names[entry.message_key]: entry.ue_id for entry in timeline
        },
        "weak_links": [
            names[entry.message_key]
            for entry in timeline
            if entry.strength is LinkStrength.WEAK
        ],
        "instances": instances,
    }


def _list_optional_steps(
    data_dir: Path, content_rev: str, variants: Iterable[str]
) -> set[str]:
    """Return the IDs of the steps that a network can leave out."""
    content = FilesystemContentAdapter(data_dir)
    built = [
        BuiltVariant.from_json(
            content.retrieve(
                content_rev, PurePosixPath("scenario", f"{variant}.json")
            )
        )
        for variant in variants
    ]
    return {
        f"{variant.variant}/{screen.key}/{step.id}"
        for variant in built
        for screen in variant.screens
        for step in screen.steps
        if isinstance(step, MessageStep) and step.optional
    }


def _describe_instance(
    instance: ProcedureInstance,
    names: Mapping[str, str],
    bindings: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    return {
        "name": instance.instance_id,
        "variant": instance.variant_key,
        "outcome": instance.outcome,
        "score": instance.confidence.score,
        "classification": instance.confidence.classification,
        "alternatives": {
            item.variant_key: item.score for item in instance.alternatives
        },
        "messages": [names[item.message_key] for item in instance.message_keys],
        "bindings": bindings,
        "is_part": instance.parent is not None,
    }


def _name_messages(
    records: Sequence[MessageRecord], frames: Mapping[int, int | None]
) -> dict[str, str]:
    """Return the name of each message in the original file, by message key.

    S1 drops the user plane, so a frame has another number afterwards. The
    time of the frame does not change.
    """
    names = {}
    for record in records:
        frame = frames.get(record.ts)
        if frame is None:
            raise EvidenceError(
                f"message {record.key} has no frame of its own in the "
                "original file"
            )
        names[record.key] = f"{frame}.{record.sub}"
    return names


def _read_frame_times(trace: Path) -> dict[int, int | None]:
    """Return the frame of each time, or None when two frames share it."""
    command = ["tshark", "-n", "-r", str(trace), "-T", "fields"]
    command += ["-e", "frame.number", "-e", "frame.time_epoch"]
    frames: dict[int, int | None] = {}
    with open_program(command) as lines:
        for line in lines:
            number, time = line.split()
            seconds, _, fraction = time.partition(".")
            ts = int(seconds + fraction.ljust(_NANOSECOND_DIGITS, "0"))
            frames[ts] = None if ts in frames else int(number)
    return frames


def format_report(accuracy: Accuracy, sources: Sequence[str]) -> Iterator[str]:
    """Return the lines of the report, with the counts beside each ratio."""
    yield f"Labelled traces: {len(sources)}"
    yield from (f"  {source}" for source in sources)
    yield ""
    yield _format_row("group", "measurement", "count", "ratio", "target", "")
    for item in accuracy.measure():
        yield _format_measurement(item)
    for group, name, need in _LATER:
        yield _format_row(group, name, "-", "-", "-", f"needs {need}")
    if accuracy.confusion:
        yield ""
        yield "Real variant, found variant, instances:"
        for (real, found), count in sorted(accuracy.confusion.items()):
            yield f"  {real:7} {found:7} {count}"
    if accuracy.margins:
        yield ""
        yield "Right variant, lowest confidence, closest other variant:"
        for variant, margin in sorted(accuracy.margins.items()):
            yield f"  {variant:7} {margin.score:<7.4f} {_format_rival(margin)}"
    if accuracy.trials:
        yield ""
        yield from _format_trials(accuracy.trials)
    if accuracy.mistakes:
        yield ""
        yield "Wrong cases:"
        yield from (f"  {mistake}" for mistake in accuracy.mistakes)


def _format_trials(trials: Sequence[Trial]) -> Iterator[str]:
    """Return a row for each run, then what no run could show."""
    yield "Trial binding: variant, run, anchor steps, steps that count:"
    untested: dict[str, set[str]] = {}
    for trial in sorted(trials, key=lambda item: (item.variant, item.trace)):
        run = f"  {trial.variant:7} {f'{trial.trace} {trial.procedure}':20}"
        if trial.result is None:
            yield f"{run} not found as this variant, FAILED"
            continue
        result = trial.result
        anchors, counted = result.anchors, result.counted
        yield (
            f"{run} {_count_bound(anchors):7} {_count_bound(counted):7} "
            f"{'ok' if result.is_passed else 'FAILED'}"
        )
        for step in result.missing:
            yield f"    {step.name}: {step.reason or step.method.value}"
        names = {step.name for step in result.untested}
        untested[trial.variant] = untested.get(trial.variant, names) & names
    if any(untested.values()):
        yield ""
        yield "Optional steps that no run has:"
        for variant, names in untested.items():
            if names:
                yield f"  {variant:7} {', '.join(sorted(names))}"


def _count_bound(steps: Sequence[TrialStep]) -> str:
    return f"{sum(step.is_bound for step in steps)}/{len(steps)}"


def _format_rival(margin: Margin) -> str:
    if margin.rival is None:
        return "none"
    return f"{margin.rival} with {margin.rival_score:.4f}"


def _format_measurement(item: Measurement) -> str:
    return _format_row(
        item.group,
        item.name,
        f"{item.count}/{item.total}",
        f"{100 * item.count / item.total:.1f} %" if item.total else "-",
        item.target.text if item.target else "-",
        item.state,
    )


def _format_row(*cells: str) -> str:
    widths = (12, 42, 9, 9, 9, 0)
    return "".join(
        cell.ljust(width) for cell, width in zip(cells, widths, strict=True)
    ).rstrip()


def _describe_source(name: str, labels: Labels) -> str:
    status = "confirmed" if labels.is_confirmed else "DRAFT"
    kind = "blind" if labels.is_blind else "not blind"
    return f"{name}: {status}, {kind}, by {labels.labelled_by}"


def _measure(args: argparse.Namespace) -> int:
    root: Path = args.results or args.golden
    paths = [directory / LABELS_FILE for directory in args.trace] or sorted(
        root.rglob(LABELS_FILE)
    )
    if not paths:
        raise LabelsError(f"no {LABELS_FILE} in {root}")
    # Read all labels first, because a wrong file must not cost a long run.
    labels_of = {
        path.parent: read_labels(path, args.golden / _SCHEMA) for path in paths
    }
    if not args.results:
        run_psim(build_environment(args.data_dir), "database", "migrate")
    accuracy = Accuracy()
    sources = []
    for directory, labels in labels_of.items():
        name = (
            directory.relative_to(root).as_posix()
            if directory.is_relative_to(root)
            else directory.name
        )
        if args.results:
            document = json.loads(
                (directory / RESULT_FILE).read_text(encoding="utf-8")
            )
        else:
            document = run_pipeline(
                directory, labels, args.data_dir, args.content_rev
            )
            target = args.data_dir / "results" / name / RESULT_FILE
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(document, indent=1) + "\n")
        accuracy.add(name, labels, Result.from_document(document))
        sources.append(_describe_source(name, labels))
    sys.stdout.writelines(
        f"{line}\n" for line in format_report(accuracy, sources)
    )
    is_bad = any(
        item.group in args.require
        and item.target is not None
        and item.state != "ok"
        for item in accuracy.measure()
    )
    return 1 if is_bad else 0


def run(argv: Sequence[str]) -> int:
    """Print the report. Return 1 on an error or a missed required target."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--golden", type=Path, default=Path("test/golden"))
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--results", type=Path, metavar="DIRECTORY")
    source.add_argument(
        "--trace", type=Path, metavar="DIRECTORY", action="append", default=[]
    )
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--content-rev")
    parser.add_argument(
        "--require",
        action="append",
        choices=GROUPS,
        default=[],
        help="fail when a target of this group is missed or has no data",
    )
    args = parser.parse_args(argv)
    if not args.results and not (args.data_dir and args.content_rev):
        parser.error("give --results, or --data-dir and --content-rev")
    try:
        return _measure(args)
    except (EvidenceError, LabelsError, PsimError, OSError, KeyError) as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
