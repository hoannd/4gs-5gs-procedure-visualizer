"""Commands `psim spec`: the Message Spec Catalog."""

import typer

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_cli.content_options import (
    DEFAULT_CONTENT_DIRECTORY,
    DEFAULT_DATA_DIRECTORY,
    ContentDirectory,
    ContentRevision,
    DataDirectory,
    PreviousRevision,
    create_validation,
    describe_content,
    show_report,
)
from psim_core.authoring.usecases.build_content_use_case import (
    BuildSpecsUseCase,
)
from psim_core.model.artifact_paths import get_spec_directory

app = typer.Typer(help="Build the Message Spec Catalog.", no_args_is_help=True)


# With one command only, Typer would leave out its name.
@app.callback()
def _keep_command_name() -> None:
    pass


@app.command()
def build(
    content_rev: ContentRevision,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
    data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY,
    previous: PreviousRevision = None,
) -> None:
    """Check the content, and write publish/spec/<content-rev>/."""
    use_case = BuildSpecsUseCase(
        create_validation(content_dir, data_dir),
        FilesystemArtifactsAdapter(data_dir),
    )
    report = use_case.execute(content_rev, previous)
    show_report(report)
    directory = data_dir / get_spec_directory(content_rev)
    typer.echo(f"{directory}: {describe_content(report)}")
