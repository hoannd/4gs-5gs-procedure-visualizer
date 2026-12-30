"""Commands `psim content`: choose the build that the viewers see."""

from typing import Annotated

import typer

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_cli.content_options import DEFAULT_DATA_DIRECTORY, DataDirectory
from psim_core.publication.usecases.activate_content_use_case import (
    ActivateContentUseCase,
)

app = typer.Typer(
    help="Choose the content that the viewers see.", no_args_is_help=True
)


# With one command only, Typer would leave out its name.
@app.callback()
def _keep_command_name() -> None:
    pass


@app.command()
def activate(
    content_rev: Annotated[
        str,
        typer.Argument(
            help="Build with a scenario/ and a spec/ directory in publish/."
        ),
    ],
    data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY,
) -> None:
    """Check a build of the content, and show it to the viewers.

    The published packs stay. To go back, activate the older build.
    """
    result = ActivateContentUseCase(
        FilesystemContentAdapter(data_dir), FilesystemArtifactsAdapter(data_dir)
    ).execute(content_rev)
    typer.echo(result.identifier)
    if result.was_cached:
        typer.echo("the content is active already, nothing to do", err=True)
