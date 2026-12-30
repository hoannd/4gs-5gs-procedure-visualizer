"""Commands `psim pack`: list, choose and withdraw the published packs."""

from typing import Annotated

import typer

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.pipeline_factory import (
    open_set_default_use_case,
    open_withdraw_use_case,
)
from psim_cli.caller_options import PersonOption, build_caller
from psim_cli.content_options import DEFAULT_DATA_DIRECTORY, DataDirectory
from psim_core.model.vocabulary import Role
from psim_core.publication.publication_pointers import PublicationPointers

app = typer.Typer(
    help="List, choose and withdraw the published packs.",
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
    *,
    pack_id: PackArgument,
    data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY,
    person: PersonOption,
) -> None:
    """Show this pack first when a viewer opens its variant."""
    caller = build_caller(person, Role.REVIEWER)
    with open_set_default_use_case(data_dir) as use_case:
        result = use_case.execute(pack_id, caller)
    typer.echo(result.identifier)
    if result.was_cached:
        typer.echo("the pack is the default already, nothing to do", err=True)


@app.command()
def withdraw(
    *,
    pack_id: PackArgument,
    data_dir: DataDirectory = DEFAULT_DATA_DIRECTORY,
    reason: Annotated[
        str,
        typer.Option(
            help="Why the pack must go. It stays in the audit log, so it "
            "must not name a subscriber."
        ),
    ],
    person: PersonOption,
) -> None:
    """Take a pack away from the viewers. The Evidence Store keeps its copy.

    To publish the same bindings again, send them to a new review.
    """
    caller = build_caller(person, Role.REVIEWER)
    with open_withdraw_use_case(data_dir) as use_case:
        result = use_case.execute(pack_id, reason, caller)
    typer.echo(result.pack_id)
    if result.was_cached:
        typer.echo("the pack is withdrawn already, nothing to do", err=True)
    typer.echo(
        f"{result.variant} shows {result.default or 'no pack'} now", err=True
    )
