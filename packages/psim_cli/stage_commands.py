"""The nine commands of the stages S1 to S9 (table C1-1)."""

import getpass
import re
from collections import Counter
from collections.abc import Callable, Iterator
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Final

import typer

from psim_adapters.input_files import read_input_file
from psim_adapters.pipeline_factory import (
    build_probe_use_case,
    open_bind_use_case,
    open_catalog,
    open_correlate_use_case,
    open_decipher_use_case,
    open_decode_inputs_use_case,
    open_detail_use_case,
    open_detect_use_case,
    open_index_use_case,
    open_ingest_use_case,
    open_node_timelines_use_case,
    open_publish_use_case,
    open_rank_use_case,
)
from psim_cli.content_options import (
    DEFAULT_CONTENT_DIRECTORY,
    ContentDirectory,
)
from psim_cli.topology_text import (
    build_topology_text,
    describe_draft,
    write_new_file,
)
from psim_core.detection.instance_ranking import RankedInstance
from psim_core.intake.usecases.ingest_trace_use_case import UploadedFile
from psim_core.model import DecodeInputs, TopologyMap
from psim_core.model.artifact_paths import (
    CURRENT_FILE_PATH,
    get_ingest_report_path,
    get_probe_report_path,
)
from psim_core.model.errors import InputDataError
from psim_core.model.node_type_rules import (
    NODE_TYPE_RULES_FILE,
    NodeTypeRules,
)
from psim_core.model.probe_rules import PROBE_RULES_FILE, ProbeRules
from psim_core.model.publication import CurrentPublication
from psim_core.model.trace_reports import ClockSource, IngestReport, ProbeReport
from psim_core.model.vocabulary import (
    InputKind,
    OutcomeCategory,
    Stage,
    TraceClass,
)
from psim_core.pipeline.stage_result import StageResult
from psim_core.publication.usecases.publish_pack_use_case import (
    PublicationRequest,
)

DataDirectory = Annotated[
    Path,
    typer.Option(
        "--data-dir",
        envvar="PSIM_DATA_DIR",
        help="Directory of the vault and of the evidence.",
    ),
]

InstanceArgument = Annotated[
    str, typer.Argument(help="Instance that `psim detect` lists.")
]
BuiltContentRevision = Annotated[
    str,
    typer.Option("--content-rev", help="Build of the content to bind to."),
]

KeyOption = Annotated[
    list[str] | None,
    typer.Option(
        "--key",
        metavar="KEY_ID",
        help="TLS key log from `psim key add-tls`, such as k-1. Repeat it "
        "for more.",
    ),
]

_CLOCK_OFFSET: Final = re.compile(
    r"(?P<point>.*\S.*)=(?P<seconds>[+-]?[0-9]{1,9}(\.[0-9]{1,9})?)",
    re.ASCII,
)
_INPUT_KINDS: Final = {
    InputKind.ONE_CASE: "one case",
    InputKind.LONG_TRACE: "long trace",
}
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


def add_commands(app: typer.Typer) -> None:
    """Add one command for each stage, in the order of the pipeline."""
    commands: dict[Stage, Callable[..., None]] = {
        Stage.INGEST: run_ingest,
        Stage.PROBE: run_probe,
        Stage.DECIPHER: run_decipher,
        Stage.INDEX: run_index,
        Stage.CORRELATE: run_correlate,
        Stage.DETECT: run_detect,
        Stage.BIND: run_bind,
        Stage.DETAIL: run_detail,
        Stage.PUBLISH: run_publish,
    }
    for stage in Stage:
        app.command(stage.value, help=_SUMMARIES[stage])(commands[stage])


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
    clock_offset: Annotated[
        list[str] | None,
        typer.Option(
            metavar="POINT=SECONDS",
            help="How far the clock of a capture point is ahead, such as "
            "core=0.75. S1 estimates the offset of the other points.",
        ),
    ] = None,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S1, print the `trace_id`, and show the clocks of the points."""
    uploads = [_parse_upload(text) for text in files]
    offsets = dict(_parse_clock_offset(text) for text in clock_offset or ())
    rules = _read_rules(content_dir)
    with open_ingest_use_case(data_dir, content_dir, rules) as use_case:
        result = use_case.execute(uploads, trace_class, offsets)
    _show_result(Stage.INGEST, result)
    path = data_dir / get_ingest_report_path(result.identifier)
    for line in _describe_clocks(IngestReport.from_json(path.read_bytes())):
        typer.echo(line, err=True)


def _parse_upload(text: str) -> UploadedFile:
    point, separator, path = text.partition("=")
    if not (separator and point.strip() and path):
        raise typer.BadParameter(
            f"{text!r} is not POINT=FILE", param_hint="POINT=FILE..."
        )
    return UploadedFile(point.strip(), Path(path))


def _parse_clock_offset(text: str) -> tuple[str, int]:
    match = _CLOCK_OFFSET.fullmatch(text)
    if match is None:
        raise typer.BadParameter(
            f"{text!r} is not POINT=SECONDS with 9 decimals at most",
            param_hint="--clock-offset",
        )
    return match["point"].strip(), int(Decimal(match["seconds"]).scaleb(9))


def _describe_clocks(report: IngestReport) -> Iterator[str]:
    points = {file.capture_point: file for file in report.files}
    if len(points) == 1:
        return
    for point, file in points.items():
        seconds = f"{Decimal(file.clock_offset_ns).scaleb(-9):+f} s"
        match file.clock_source:
            case ClockSource.REFERENCE:
                yield f"clock of {point}: reference"
            case ClockSource.DECLARED:
                yield f"clock of {point}: {seconds}, declared"
            case ClockSource.ESTIMATED:
                yield (
                    f"clock of {point}: {seconds}, from "
                    f"{file.common_packets} packets that "
                    f"{file.clock_compared_with} has too"
                )
            case ClockSource.UNKNOWN:
                yield (
                    f"clock of {point}: not corrected, no other point has "
                    "the same packets. Use --clock-offset if you know it"
                )


def run_probe(
    data_dir: DataDirectory,
    trace_id: Annotated[str, typer.Argument(help="Answer of `psim ingest`.")],
    topology_draft: Annotated[
        Path | None,
        typer.Option(
            help="Write the suggested nodes to this new YAML file. Correct "
            "it, and give it to `psim decipher --topology`."
        ),
    ] = None,
    key: KeyOption = None,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S2, print the key of the report, and show a summary."""
    use_case = build_probe_use_case(
        data_dir,
        _read_rules(content_dir),
        read_input_file(content_dir / NODE_TYPE_RULES_FILE, NodeTypeRules),
    )
    result = use_case.execute(trace_id, key or ())
    _show_result(Stage.PROBE, result)
    path = data_dir / get_probe_report_path(trace_id, result.identifier)
    report = ProbeReport.from_json(path.read_bytes())
    for line in _describe_probe(report):
        typer.echo(line, err=True)
    draft = use_case.retrieve_draft(trace_id, result.identifier)
    for line in describe_draft(draft):
        typer.echo(line, err=True)
    typer.echo(f"psim {Stage.PROBE}: {path}", err=True)
    if topology_draft is not None:
        write_new_file(topology_draft, build_topology_text(draft))
        typer.echo(f"psim {Stage.PROBE}: {topology_draft}", err=True)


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
    connections = Counter(
        (item.state, item.version or "", item.reason or "")
        for item in report.tls
    )
    for (state, version, reason), count in sorted(connections.items()):
        name = f"{version or 'TCP'} connections, {state}"
        yield f"{name}: {count}{f' ({reason})' if reason else ''}"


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
    key: KeyOption = None,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S3 and print the `manifest_id`."""
    for option, values in (("--decode-as", decode_as), ("--key", key)):
        if inputs is not None and values:
            raise typer.BadParameter(
                "the file of --inputs has these rules already",
                param_hint=option,
            )
    topology_map = read_input_file(topology, TopologyMap)
    rules = _read_rules(content_dir)
    if inputs is not None:
        decode_inputs = read_input_file(inputs, DecodeInputs)
    else:
        with open_decode_inputs_use_case(
            data_dir, content_dir, rules, decode_as or ()
        ) as build:
            decode_inputs = build.execute(topology_map, key or ())
    with open_decipher_use_case(data_dir, rules) as use_case:
        result = use_case.execute(decode_inputs, topology_map, created_by)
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


def run_correlate(
    data_dir: DataDirectory,
    manifest_id: Annotated[
        str, typer.Argument(help="Answer of `psim decipher`.")
    ],
    *,
    nodes: Annotated[
        bool,
        typer.Option(
            "--nodes", help="List the messages of each node, of no UE."
        ),
    ] = False,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S5, print the `correlation_rev`, and list the UEs."""
    with open_correlate_use_case(data_dir, content_dir) as use_case:
        result = use_case.execute(manifest_id)
    _show_result(Stage.CORRELATE, result)
    with open_catalog() as entries:
        contexts = entries.retrieve_contexts(result.identifier)
        quality = entries.retrieve_correlation(result.identifier).quality
    for item in contexts:
        interfaces = (f"{k} {n}" for k, n in item.interfaces.items())
        typer.echo(f"{item.ue_id}: {', '.join(interfaces)}", err=True)
        # The text has message keys and the name of the rule, and no value.
        for conflict in item.conflicts:
            typer.echo(f"{item.ue_id}: conflict with {conflict}", err=True)
    typer.echo(
        f"psim correlate: {quality.contexts} UEs, "
        f"{quality.orphan_messages} messages without a subscriber, "
        f"{quality.correlation_conflicts} conflicts",
        err=True,
    )
    if nodes:
        with open_node_timelines_use_case(data_dir) as use_case:
            timelines = use_case.execute(result.identifier)
        for node, keys in timelines.items():
            typer.echo(f"{node}: {' '.join(keys)}", err=True)


def run_detect(  # noqa: PLR0913, PLR0917 - one for each option
    data_dir: DataDirectory,
    correlation_rev: Annotated[
        str, typer.Argument(help="Answer of `psim correlate`.")
    ],
    variant: Annotated[
        str | None,
        typer.Option(
            help="Print the ID of the best instance of this variant, such as "
            "4g/3a, in place of the `detection_rev`."
        ),
    ] = None,
    content_rev: Annotated[
        str | None,
        typer.Option(
            help="Build of the content. With it, the order also counts the "
            "steps that will probably have a message."
        ),
    ] = None,
    outcome: Annotated[
        OutcomeCategory,
        typer.Option(help="Outcome that comes first in the order."),
    ] = OutcomeCategory.SUCCESS,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S6, print the `detection_rev`, and rank the instances."""
    with open_detect_use_case(data_dir, content_dir) as use_case:
        result = use_case.execute(correlation_rev)
    with open_rank_use_case(data_dir) as ranking:
        overview = ranking.execute(result.identifier, content_rev, outcome)
    if variant is not None:
        # The first instance of a variant is its best one.
        best = next(
            (
                item.instance
                for item in overview.instances
                if item.instance.variant_key == variant
            ),
            None,
        )
        if best is None:
            raise InputDataError(f"the trace has no instance of {variant}")
        result = result._replace(identifier=best.instance_id)
    _show_result(Stage.DETECT, result)
    typer.echo(f"input: {_INPUT_KINDS[overview.input_kind]}", err=True)
    if overview.proposed is not None:
        typer.echo(
            f"proposed: {overview.proposed.instance_id}, "
            f"{overview.proposed.variant_key}",
            err=True,
        )
    for ranked in overview.instances:
        typer.echo(_describe_instance(ranked), err=True)
    if not overview.instances:
        typer.echo("psim detect: no procedure found", err=True)


def _describe_instance(ranked: RankedInstance) -> str:
    item = ranked.instance
    parts = [
        f"{item.instance_id}: {item.variant_key} number {ranked.rank}",
        item.outcome,
        f"confidence {item.confidence.score}",
        f"{len(item.message_keys)} messages",
    ]
    if ranked.expected_steps is not None:
        parts.append(f"about {ranked.expected_steps} steps with a message")
    if ranked.partial_messages:
        parts.append(f"{ranked.partial_messages} read in part")
    return ", ".join(parts)


def run_bind(
    data_dir: DataDirectory,
    instance_id: InstanceArgument,
    content_rev: BuiltContentRevision,
) -> None:
    """Run S7, print the `instance_id`, and list the bindings."""
    with open_bind_use_case(data_dir) as use_case:
        result = use_case.execute(instance_id, content_rev)
    _show_result(Stage.BIND, result)
    with open_catalog() as entries:
        bindings = entries.retrieve_bindings(instance_id, content_rev)
        revision = entries.retrieve_content_revision(content_rev)
    order = [step for steps in revision.variants.values() for step in steps]
    for item in sorted(bindings, key=lambda b: order.index(b.step_id)):
        typer.echo(
            f"{item.step_id}: {item.state}, {item.method}, "
            f"{' '.join(item.message_keys) or item.reason}",
            err=True,
        )


def run_publish(  # noqa: PLR0913 - one for each option
    *,
    data_dir: DataDirectory,
    instance_id: InstanceArgument,
    content_rev: BuiltContentRevision,
    approved_by: Annotated[
        str,
        typer.Option(
            help="Person who looked at the bindings and approves the pack."
        ),
    ],
    prepared_by: Annotated[
        str,
        typer.Option(
            default_factory=getpass.getuser,
            show_default="the user of the machine",
            help="Person who made the bindings.",
        ),
    ],
    confirm: Annotated[
        list[str] | None,
        typer.Option(
            metavar="STEP",
            help="Step with a weak binding or a conflict of roles that the "
            "person looked at, such as 4g/3a/main/s2. Repeat it for more.",
        ),
    ] = None,
    label: Annotated[
        str | None,
        typer.Option(
            help="Text for the list of the packs. All viewers see it, so it "
            "must not name a subscriber."
        ),
    ] = None,
    make_default: Annotated[
        bool,
        typer.Option(
            "--make-default",
            help="Show this pack first, also when the variant has another "
            "good pack.",
        ),
    ] = False,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Run S9 and print the `pack_id`.

    The pack has false values in the place of those that name a subscriber
    or a node.
    """
    request = PublicationRequest(
        instance_id=instance_id,
        content_rev=content_rev,
        prepared_by=prepared_by,
        approved_by=approved_by,
        confirmed_steps=frozenset(confirm or ()),
        label=label,
        make_default=make_default,
    )
    with open_publish_use_case(data_dir, content_dir) as use_case:
        result = use_case.execute(request)
    _show_result(Stage.PUBLISH, result)
    current = CurrentPublication.from_json(
        (data_dir / CURRENT_FILE_PATH).read_bytes()
    )
    if current.content_rev != content_rev:
        typer.echo(
            f"psim publish: the viewers see the content {current.content_rev}; "
            f"`psim content activate {content_rev}` changes that",
            err=True,
        )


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
