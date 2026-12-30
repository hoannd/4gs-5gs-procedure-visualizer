"""Commands `psim trace`: delete a trace."""

from typing import Annotated

import typer

from psim_adapters.pipeline_factory import open_purge_use_case
from psim_cli.caller_options import PersonOption, build_caller
from psim_cli.stage_commands import DataDirectory
from psim_core.model.audit import check_reason
from psim_core.model.vocabulary import Role
from psim_core.publication.usecases.purge_trace_use_case import TracePurge

app = typer.Typer(help="Delete a trace.", no_args_is_help=True)


# With one command only, Typer would leave out its name.
@app.callback()
def _keep_command_name() -> None:
    pass


@app.command()
def purge(
    *,
    data_dir: DataDirectory,
    trace_id: Annotated[str, typer.Argument(help="Answer of `psim ingest`.")],
    reason: Annotated[
        str,
        typer.Option(help="Why the trace must go, for the audit log."),
    ],
    yes: Annotated[
        bool, typer.Option("--yes", help="Delete without a question.")
    ] = False,
    person: PersonOption,
) -> None:
    """Delete a trace with its files, results, keys and pseudonym secret.

    Nobody can undo this, and PSIM does not take the same packets again. The
    published packs with false values stay. Run the command again when it
    stopped in the middle.
    """
    # Before the question, and not after it.
    reason = check_reason(reason)
    # The log names the first role that allows it: that of the custodian, when
    # the person is on the list of the trace.
    caller = build_caller(person, Role.TRACE_CUSTODIAN, Role.ADMIN)
    with open_purge_use_case(data_dir) as use_case:
        found = use_case.plan(trace_id, caller)
        if not found.is_done:
            typer.echo(_describe(found), err=True)
            if not yes:
                typer.confirm(
                    "Delete it? Nobody can undo this.", abort=True, err=True
                )
        found = use_case.execute(trace_id, reason, caller)
    typer.echo(trace_id)
    if found.is_done:
        typer.echo("the trace is deleted already, nothing to do", err=True)


def _describe(found: TracePurge) -> str:
    trace = found.trace
    return "\n".join(
        (
            f"{trace.trace_class} trace with {trace.frame_count} frames, "
            f"{trace.status}",
            f"keys that go: {_join(found.key_ids)}",
            f"packs that go: {_join(found.removed_packs)}",
            f"published packs that stay: {_join(found.kept_packs)}",
        )
    )


def _join(names: tuple[str, ...]) -> str:
    return ", ".join(names) or "none"
