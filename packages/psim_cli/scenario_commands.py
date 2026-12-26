"""Commands `psim scenario`: check, build and preview scenarios."""

from typing import Annotated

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
from psim_cli.mermaid_preview import render_variant
from psim_core.authoring.usecases.build_content_use_case import (
    BuildScenariosUseCase,
)
from psim_core.authoring.usecases.preview_variant_use_case import (
    PreviewVariantUseCase,
)
from psim_core.model.artifact_paths import get_scenario_directory

app = typer.Typer(
    help="Check, build and preview scenarios.", no_args_is_help=True
)


@app.command()
def validate(
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
    data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY,
    previous: PreviousRevision = None,
) -> None:
    """Check all content files, and write one line for each finding."""
    report = create_validation(content_dir, data_dir).execute(previous)
    show_report(report)
    typer.echo(f"valid: {describe_content(report)}")


@app.command()
def build(
    content_rev: ContentRevision,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
    data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY,
    previous: PreviousRevision = None,
) -> None:
    """Check the content, and write publish/scenario/<content-rev>/."""
    use_case = BuildScenariosUseCase(
        create_validation(content_dir, data_dir),
        FilesystemArtifactsAdapter(data_dir),
    )
    report = use_case.execute(content_rev, previous)
    show_report(report)
    directory = data_dir / get_scenario_directory(content_rev)
    typer.echo(f"{directory}: {describe_content(report)}")


@app.command()
def preview(
    variant: Annotated[str, typer.Argument(help="Variant, such as 4g/3a.")],
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
    data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY,
) -> None:
    """Write the diagrams of one variant as Markdown with Mermaid."""
    use_case = PreviewVariantUseCase(create_validation(content_dir, data_dir))
    report, built = use_case.execute(variant)
    show_report(report)
    if built is not None:
        typer.echo(render_variant(built), nl=False)
