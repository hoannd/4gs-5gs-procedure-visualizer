"""The nine commands of the stages S1 to S9 (table C1-1)."""

import getpass
from collections.abc import Callable
from pathlib import Path
from typing import Annotated, Final

import typer

from psim_cli.input_files import read_input_file
from psim_cli.pipeline_factory import open_decipher_use_case
from psim_core.model import DecodeInputs, TopologyMap
from psim_core.model.vocabulary import Stage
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
    Stage.INGEST: "R0-07",
    Stage.PROBE: "R0-07",
    Stage.INDEX: "R0-09",
    Stage.CORRELATE: "R0-11",
    Stage.DETECT: "R0-11",
    Stage.BIND: "R0-11",
    Stage.DETAIL: "R0-08",
    Stage.PUBLISH: "R0-11",
}


def add_commands(app: typer.Typer) -> None:
    """Add one command for each stage, in the order of the pipeline."""
    ready = {Stage.DECIPHER: run_decipher}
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


def run_decipher(
    data_dir: DataDirectory,
    inputs: Annotated[
        Path,
        typer.Option(help="Block `inputs` of the Decode Manifest, as JSON."),
    ],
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
) -> None:
    """Run S3 and print the `manifest_id`."""
    decode_inputs = read_input_file(inputs, DecodeInputs)
    topology_map = read_input_file(topology, TopologyMap)
    with open_decipher_use_case(data_dir) as use_case:
        result = use_case.execute(decode_inputs, topology_map, created_by)
    _show_result(Stage.DECIPHER, result)


def _show_result(stage: Stage, result: StageResult) -> None:
    # Only the identifier goes to stdout, so that a script can read it.
    typer.echo(result.identifier)
    if result.was_cached:
        typer.echo(
            f"psim {stage}: the result exists already, nothing to do", err=True
        )
