"""The nine commands of the stages S1 to S9 (table C1-1)."""

import getpass
from collections import Counter
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Annotated, Final

import typer

from psim_adapters.input_files import read_input_file
from psim_adapters.pipeline_factory import (
    build_probe_use_case,
    open_decipher_use_case,
    open_decode_inputs_use_case,
    open_detail_use_case,
    open_index_use_case,
    open_ingest_use_case,
)
from psim_cli.content_options import (
    DEFAULT_CONTENT_DIRECTORY,
    ContentDirectory,
)
from psim_core.intake.usecases.ingest_trace_use_case import UploadedFile
from psim_core.model import DecodeInputs, TopologyMap
from psim_core.model.artifact_paths import get_probe_report_path
from psim_core.model.probe_rules import PROBE_RULES_FILE, ProbeRules
from psim_core.model.trace_reports import ProbeReport
from psim_core.model.vocabulary import Stage, TraceClass
from psim_core.pipeline.stage_result import StageResult

DataDirectory = Annotated[
    Path,
    typer.Option(
        "--data-dir",
        envvar="PSIM_DATA_DIR",
        help="Directory of the vault and of the evidence.",
    ),
]

_SUMMARIES: Final = {
    Stage.INGEST: "S1: merge the uploaded files into one trace.",
    Stage.PROBE: "S2: find the security algorithms and the connections.",
    Stage.DECIPHER: "S3: fix the Decode Manifest and make the derived trace.",
    Stage.INDEX: "S4: write the Message Index.",
    Stage.CORRELATE: "S5: group the messages by UE.",
    Stage.DETECT: "S6: find the procedures of each UE.",
    Stage.BIND: "S7: bind the steps of a scenario to messages.",
    Stage.DETAIL: "S8: decode the bound messages in full.",
    Stage.PUBLISH: "S9: close and publish the Evidence Pack.",
}

# Work package that brings each command. Until then the command fails, so
# that nobody takes a missing stage for a finished stage.
_PENDING: Final = {
    Stage.CORRELATE: "R0-11",
    Stage.DETECT: "R0-11",
    Stage.BIND: "R0-11",
    Stage.PUBLISH: "R0-11",
}


def add_commands(app: typer.Typer) -> None:
    """Add one command for each stage, in the order of the pipeline."""
    ready: dict[Stage, Callable[..., None]] = {
        Stage.INGEST: run_ingest,
        Stage.PROBE: run_probe,
        Stage.DECIPHER: run_decipher,
        Stage.INDEX: run_index,
        Stage.DETAIL: run_detail,
    }
    for stage in Stage:
        summary = _SUMMARIES[stage]
        if stage in ready:
            app.command(stage.value, help=summary)(ready[stage])
            continue
        work_package = _PENDING[stage]
        app.command(
            stage.value,
            help=f"{summary} Arrives with {work_package}.",
            # The arguments are not known yet, so accept all of them.
            context_settings={
                "allow_extra_args": True,
                "ignore_unknown_options": True,
            },
        )(_build_pending_command(stage, work_package))


def _build_pending_command(
    stage: Stage, work_package: str
) -> Callable[[typer.Context], None]:
    def fail(context: typer.Context) -> None:
        del context
        typer.echo(
            f"psim {stage}: not available yet, it arrives with {work_package}",
            err=True,
        )
        raise typer.Exit(1)

    return fail


def run_ingest(
    data_dir: DataDirectory,
    trace_class: Annotated[
        TraceClass,
        typer.Option(help="Origin of the trace. It cannot change later."),
    ],
    files: Annotated[
        list[str],
        typer.Argument(
            metavar="POINT=FILE...",
            help="Capture point and file, such as core=trace.pcapng.",
        ),
    ],
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S1 and print the `trace_id`."""
    uploads = [_parse_upload(text) for text in files]
    with open_ingest_use_case(data_dir, _read_rules(content_dir)) as use_case:
        result = use_case.execute(uploads, trace_class)
    _show_result(Stage.INGEST, result)


def _parse_upload(text: str) -> UploadedFile:
    point, separator, path = text.partition("=")
    if not (separator and point.strip() and path):
        raise typer.BadParameter(
            f"{text!r} is not POINT=FILE", param_hint="POINT=FILE..."
        )
    return UploadedFile(point.strip(), Path(path))


def run_probe(
    data_dir: DataDirectory,
    trace_id: Annotated[str, typer.Argument(help="Answer of `psim ingest`.")],
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S2, print the key of the report, and show a summary."""
    use_case = build_probe_use_case(data_dir, _read_rules(content_dir))
    result = use_case.execute(trace_id)
    _show_result(Stage.PROBE, result)
    path = data_dir / get_probe_report_path(trace_id, result.identifier)
    report = ProbeReport.from_json(path.read_bytes())
    for line in _describe_probe(report):
        typer.echo(line, err=True)
    typer.echo(f"psim {Stage.PROBE}: {path}", err=True)


def _describe_probe(report: ProbeReport) -> Iterator[str]:
    for item in report.protocols:
        yield (
            f"{item.protocol}: {item.transport} port {item.port}, "
            f"{item.messages} messages in {item.frames} frames"
        )
    for unknown in report.unknown_ports:
        yield (
            f"unknown protocol: {unknown.transport} port {unknown.port}, "
            f"{unknown.frames} frames"
        )
    for context in report.nas:
        yield (
            f"{context.context}: {context.ue_ref}, {context.ciphering} and "
            f"{context.integrity}, {context.ciphered} ciphered messages"
        )
    if report.nas_without_context:
        yield (
            f"no algorithm known: {report.nas_without_context} ciphered "
            "NAS messages"
        )
    for state, count in sorted(Counter(c.state for c in report.tls).items()):
        yield f"TCP connections, {state}: {count}"


def _read_rules(content_dir: Path) -> ProbeRules:
    return read_input_file(content_dir / PROBE_RULES_FILE, ProbeRules)


def run_decipher(  # noqa: PLR0913, PLR0917 - one for each option
    data_dir: DataDirectory,
    topology: Annotated[
        Path, typer.Option(help="Topology Map of the trace, as YAML.")
    ],
    created_by: Annotated[
        str,
        typer.Option(
            default_factory=getpass.getuser,
            show_default="the user of the machine",
            help="Person who starts the stage.",
        ),
    ],
    inputs: Annotated[
        Path | None,
        typer.Option(
            help="Block `inputs` of a Decode Manifest, as JSON, to repeat an "
            "earlier run. Without it, the command fills the block."
        ),
    ] = None,
    decode_as: Annotated[
        list[str] | None,
        typer.Option(
            metavar="RULE",
            help="Port of this trace, such as tcp.port==8080,http2.",
        ),
    ] = None,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S3 and print the `manifest_id`."""
    if inputs is not None and decode_as:
        raise typer.BadParameter(
            "the file of --inputs has these rules already",
            param_hint="--decode-as",
        )
    topology_map = read_input_file(topology, TopologyMap)
    rules = _read_rules(content_dir)
    if inputs is not None:
        decode_inputs = read_input_file(inputs, DecodeInputs)
    else:
        with open_decode_inputs_use_case(
            content_dir, rules, decode_as or ()
        ) as build:
            decode_inputs = build.execute(topology_map)
    rules_rev = rules.compute_rev()
    with open_decipher_use_case(data_dir) as use_case:
        result = use_case.execute(
            decode_inputs, topology_map, rules_rev, created_by
        )
    _show_result(Stage.DECIPHER, result)


def run_index(
    data_dir: DataDirectory,
    manifest_id: Annotated[
        str, typer.Argument(help="Answer of `psim decipher`.")
    ],
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S4 and print the `manifest_id`."""
    with open_index_use_case(data_dir, content_dir) as use_case:
        result = use_case.execute(manifest_id)
    _show_result(Stage.INDEX, result)


def run_detail(
    data_dir: DataDirectory,
    identifier: Annotated[
        str,
        typer.Argument(
            metavar="INSTANCE_ID|MANIFEST_ID",
            help="Procedure Instance, or a manifest together with --key.",
        ),
    ],
    keys: Annotated[
        list[str] | None,
        typer.Option(
            "--key",
            metavar="KEY",
            help="Message of the manifest, such as 355.0. Repeat it for more.",
        ),
    ] = None,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S8 and print the number of new message details."""
    is_manifest = identifier.startswith("mf-")
    if is_manifest and not keys:
        raise typer.BadParameter(
            "a manifest needs the messages to decode", param_hint="--key"
        )
    if keys and not is_manifest:
        raise typer.BadParameter(
            "an instance has its messages already", param_hint="--key"
        )
    with open_detail_use_case(data_dir, content_dir) as use_case:
        count = (
            use_case.execute_keys(identifier, keys)
            if keys
            else use_case.execute(identifier)
        )
    typer.echo(count)


def _show_result(stage: Stage, result: StageResult) -> None:
    # Only the identifier goes to stdout, so that a script can read it.
    typer.echo(result.identifier)
    if result.was_cached:
        typer.echo(
            f"psim {stage}: the result exists already, nothing to do", err=True
        )
