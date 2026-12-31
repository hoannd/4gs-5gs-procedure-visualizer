"""Commands `psim content`: choose the build that the viewers see."""

from typing import Annotated

import typer

from psim_adapters.pipeline_factory import open_activate_use_case
from psim_cli.caller_options import PersonOption, build_caller
from psim_cli.content_options import DEFAULT_DATA_DIRECTORY, DataDirectory
from psim_core.model.vocabulary import Role

app = typer.Typer(
    help="Choose the content that the viewers see.", no_args_is_help=True
)


# With one command only, Typer would leave out its name.
@app.callback()
def _keep_command_name() -> None:
    pass


@app.command()
def activate(
    *,
    content_rev: Annotated[
        str,
        typer.Argument(
            help="Build with a scenario/ and a spec/ directory in publish/."
        ),
    ],
    data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY,
    person: PersonOption,
) -> None:
    """Check a build of the content, and show it to the viewers.

    The published packs stay. To go back, activate the older build.
    """
    caller = build_caller(person, Role.ADMIN)
    with open_activate_use_case(data_dir) as use_case:
        result = use_case.execute(content_rev, caller)
    typer.echo(result.identifier)
    if result.was_cached:
        typer.echo("the content is active already, nothing to do", err=True)
