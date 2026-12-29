"""Commands `psim audit`: check the audit log."""

from typing import Annotated

import typer

from psim_adapters.pipeline_factory import open_verify_audit_use_case
from psim_core.model.audit import AuditAnchor

app = typer.Typer(help="Check the audit log.", no_args_is_help=True)


# With one command only, Typer would leave out its name.
@app.callback()
def _keep_command_name() -> None:
    pass


def _parse_anchor(text: str) -> AuditAnchor:
    seq, _, digest = text.partition(":")
    if not (seq.isascii() and seq.isdigit()):
        raise typer.BadParameter("write the anchor as <seq>:<hash>")
    try:
        return AuditAnchor(seq=int(seq), hash=digest)
    except ValueError:
        raise typer.BadParameter("write the anchor as <seq>:<hash>") from None


@app.command()
def verify(
    *,
    anchor: Annotated[
        AuditAnchor | None,
        typer.Option(
            parser=_parse_anchor,
            metavar="SEQ:HASH",
            help="An older end of the log, from outside this machine.",
        ),
    ] = None,
) -> None:
    """Follow the chain of hashes. The exit code is 1 for a wrong event.

    The output ends with the number and the hash of the last event, which is
    the next anchor.
    """
    with open_verify_audit_use_case() as use_case:
        report = use_case.execute(anchor)
    for item in report.breaks:
        typer.echo(item.describe(), err=True)
    if report.last is None:
        typer.echo("the audit log is empty", err=True)
    else:
        typer.echo(
            f"{report.event_count} events, {len(report.breaks)} wrong", err=True
        )
        typer.echo(f"{report.last.seq}:{report.last.hash}")
    if report.breaks:
        raise typer.Exit(1)
