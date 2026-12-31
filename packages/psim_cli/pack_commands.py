"""Commands `psim pack`: list, choose, withdraw and export published packs."""

from pathlib import Path
from typing import Annotated

import typer

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.filesystem.zip_portable_copies_adapter import (
    ZipPortableCopiesAdapter,
)
from psim_adapters.pipeline_factory import open_withdraw_use_case
from psim_cli.content_options import DEFAULT_DATA_DIRECTORY, DataDirectory
from psim_core.publication.publication_pointers import PublicationPointers
from psim_core.publication.usecases.export_packs_use_case import (
    ExportPacksUseCase,
)
from psim_core.publication.usecases.set_default_pack_use_case import (
    SetDefaultPackUseCase,
)

app = typer.Typer(
    help="List, choose, withdraw and export the published packs.",
    no_args_is_help=True,
)

PackArgument = Annotated[
    str,
    typer.Argument(metavar="PACK_ID", help="Pack that `psim pack list` shows."),
]


@app.command(name="list")
def list_packs(data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY) -> None:
    """Write one line for each published pack, with tabs between the parts.

    The parts are the variant, the pack, `default` or `-`, the status, the
    outcome, the privacy profile, the build of the content and the label.
    """
    index = PublicationPointers(
        FilesystemArtifactsAdapter(data_dir)
    ).read_index()
    for variant, packs in index.variants.items() if index else ():
        for pack in packs.packs:
            parts = (
                variant,
                pack.pack_id,
                "default" if pack.pack_id == packs.default else "-",
                pack.status or "published",
                pack.outcome,
                pack.privacy_profile,
                pack.content_rev,
                pack.label or "-",
            )
            typer.echo("\t".join(parts))


@app.command()
def set_default(
    pack_id: PackArgument, data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY
) -> None:
    """Show this pack first when a viewer opens its variant."""
    result = SetDefaultPackUseCase(
        FilesystemArtifactsAdapter(data_dir)
    ).execute(pack_id)
    typer.echo(result.identifier)
    if result.was_cached:
        typer.echo("the pack is the default already, nothing to do", err=True)


@app.command()
def withdraw(
    pack_id: PackArgument, data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY
) -> None:
    """Take a pack away from the viewers. The Evidence Store keeps its copy.

    To publish the same bindings again, send them to a new review.
    """
    with open_withdraw_use_case(data_dir) as use_case:
        result = use_case.execute(pack_id)
    typer.echo(result.pack_id)
    if result.was_cached:
        typer.echo("the pack is withdrawn already, nothing to do", err=True)
    typer.echo(
        f"{result.variant} shows {result.default or 'no pack'} now", err=True
    )


@app.command()
def export(
    target: Annotated[
        Path, typer.Argument(metavar="FILE", help="The new ZIP file.")
    ],
    app_dir: Annotated[
        Path,
        typer.Option(
            envvar="PSIM_PORTABLE_APP_DIR",
            help="Web application from `npm run build:portable`. The image "
            "of the worker has it.",
        ),
    ],
    packs: Annotated[
        list[str] | None,
        typer.Option(
            "--pack",
            metavar="PACK_ID",
            help="Only this pack. Repeat the option for more packs.",
        ),
    ] = None,
    without_spec: Annotated[  # noqa: FBT002
        bool,
        typer.Option(
            "--without-spec",
            help="Leave out the IEs of the spec. The tab Spec then has the "
            "name of the message, the clause and a link.",
        ),
    ] = False,
    data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY,
) -> None:
    """Write the published packs into a file for a computer without a network.

    The file has the content that the viewers see now. A pack with real
    values stops the command.
    """
    result = ExportPacksUseCase(
        FilesystemContentAdapter(data_dir),
        FilesystemArtifactsAdapter(data_dir),
        ZipPortableCopiesAdapter(app_dir, target),
    ).execute(packs or (), has_spec_ies=not without_spec)
    typer.echo(target)
    typer.echo(
        f"content {result.content_rev}, "
        f"packs {', '.join(result.pack_ids) or 'none'}",
        err=True,
    )
