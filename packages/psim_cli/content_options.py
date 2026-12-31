"""Options and output that the content commands share."""

from pathlib import Path
from typing import Annotated

import typer

from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    FilesystemContentSourcesAdapter,
)
from psim_core.authoring.usecases.validate_content_use_case import (
    ContentReport,
    ValidateContentUseCase,
)
from psim_core.model.scenario import ScenarioVariant

ContentDirectory = Annotated[
    Path,
    typer.Option(
        "--content-dir",
        # The image of the worker sets it.
        envvar="PSIM_CONTENT_DIR",
        help="Directory of the content files.",
    ),
]
DataDirectory = Annotated[
    Path,
    typer.Option(
        "--data-dir",
        envvar="PSIM_DATA_DIR",
        help="Data directory. The build goes into publish/ inside it.",
    ),
]
ContentRevision = Annotated[
    str,
    typer.Option("--content-rev", help="Git commit that has this content."),
]
PreviousRevision = Annotated[
    str | None,
    typer.Option(
        "--previous",
        help="Earlier build whose step IDs must keep their meaning.",
    ),
]
DEFAULT_CONTENT_DIRECTORY = Path("content")
DEFAULT_DATA_DIRECTORY = Path(".data")


def create_validation(
    content_directory: Path, data_directory: Path
) -> ValidateContentUseCase:
    """Return the check of a content directory."""
    return ValidateContentUseCase(
        FilesystemContentSourcesAdapter(content_directory),
        FilesystemContentAdapter(data_directory),
    )


def show_report(report: ContentReport) -> None:
    """Write the findings to stderr, and stop with code 1 for an error."""
    for issue in report.issues:
        typer.echo(str(issue), err=True)
    if report.has_errors:
        raise typer.Exit(1)


def describe_content(report: ContentReport) -> str:
    """Return how much content the check covered."""
    variants = len(report.content.list_files(ScenarioVariant))
    entries = len(report.content.map_spec_entries())
    return f"{variants} variants and {entries} Spec Entries"
