"""Commands `psim spec`: the Message Spec Catalog."""

from pathlib import Path
from typing import Annotated

import typer

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    FilesystemContentSourcesAdapter,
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
from psim_cli.spec_changes_text import describe_changes
from psim_core.authoring.usecases.build_content_use_case import (
    BuildSpecsUseCase,
)
from psim_core.authoring.usecases.compare_specs_use_case import (
    CompareSpecsUseCase,
)
from psim_core.model.artifact_paths import get_spec_directory

app = typer.Typer(
    help="Build and compare the Message Spec Catalog.", no_args_is_help=True
)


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


@app.command()
def changes(
    base_dir: Annotated[
        Path,
        typer.Option("--base-dir", help="Directory of the earlier content."),
    ],
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Write what changed in the entries since the earlier content."""
    use_case = CompareSpecsUseCase(
        FilesystemContentSourcesAdapter(base_dir),
        FilesystemContentSourcesAdapter(content_dir),
    )
    typer.echo("\n".join(describe_changes(use_case.execute())))
