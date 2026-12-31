"""Entry point of the program `psim`."""

import sys

import typer

from psim_cli import (
    audit_commands,
    backup_command,
    content_commands,
    database_commands,
    instance_commands,
    key_commands,
    pack_commands,
    restore_commands,
    review_commands,
    reviewer_commands,
    scenario_commands,
    spec_commands,
    stage_commands,
    trace_commands,
)
from psim_core.model.errors import PsimError

# A traceback with local values can show subscriber data.
app = typer.Typer(
    help="Tools and pipeline stages of PSIM.",
    no_args_is_help=True,
    add_completion=False,
    pretty_exceptions_enable=False,
)
stage_commands.add_commands(app)
app.command(name="backup")(backup_command.back_up)
app.command(name="backup-age")(backup_command.show_backup_age)
app.add_typer(audit_commands.app, name="audit")
app.add_typer(content_commands.app, name="content")
app.add_typer(database_commands.app, name="database")
app.add_typer(instance_commands.app, name="instance")
app.add_typer(key_commands.app, name="key")
app.add_typer(pack_commands.app, name="pack")
app.add_typer(restore_commands.app, name="restore")
app.add_typer(review_commands.app, name="review")
app.add_typer(reviewer_commands.app, name="reviewer")
app.add_typer(scenario_commands.app, name="scenario")
app.add_typer(spec_commands.app, name="spec")
app.add_typer(trace_commands.app, name="trace")


def main() -> None:
    """Run a command. The exit code is 1 for a fault, 2 for wrong usage."""
    try:
        app()
    except PsimError as err:
        sys.stderr.write(f"psim: {err}\n")
        sys.exit(1)
