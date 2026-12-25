"""Entry point of the command line program `psim`."""

import sys

import typer

from psim_cli import stage_commands
from psim_core.model.errors import PsimError

# Without the option, Typer shows the local variables of a failure, and they
# can hold subscriber data.
app = typer.Typer(
    name="psim",
    help="Turn the trace of a 4G or 5GS network into evidence.",
    no_args_is_help=True,
    pretty_exceptions_enable=False,
)
stage_commands.add_commands(app)


def main() -> None:
    """Run the program. The exit code is 1 for a failure, 2 for wrong usage."""
    try:
        app()
    except PsimError as err:
        sys.stderr.write(f"psim: {err}\n")
        sys.exit(1)
