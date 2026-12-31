"""Commands `psim restore`: bring a backup to a new server."""

from pathlib import Path
from typing import Annotated

import typer

from psim_adapters.pipeline_factory import (
    build_restore_files_use_case,
    open_check_restored_use_case,
    open_restore_publication_use_case,
)
from psim_cli.audit_commands import AnchorOption
from psim_cli.caller_options import PersonOption, build_caller
from psim_cli.stage_commands import DataDirectory
from psim_core.model.vocabulary import Role

app = typer.Typer(
    help="Restore a backup. `restore.sh` of the release runs these commands.",
    no_args_is_help=True,
)

BackupsDirectory = Annotated[
    Path, typer.Argument(help="Directory of the backups.")
]


@app.command()
def files(
    *,
    data_dir: DataDirectory,
    source: BackupsDirectory,
    backup: Annotated[
        str | None,
        typer.Option(help="Name of the backup.", show_default="the newest"),
    ] = None,
) -> None:
    """Check the dumps of a backup, and copy its traces and packs.

    The data directory must be empty. The output is the name of the backup.
    A file that is lost does not stop the command: `psim restore check` tells
    it again.
    """
    result = build_restore_files_use_case(data_dir, source).execute(backup)
    for path in result.lost_files:
        typer.echo(f"the backup has no good copy of {path}", err=True)
    count = len(result.record.files) - len(result.lost_files)
    typer.echo(f"files: {count} of {len(result.record.files)}", err=True)
    typer.echo(result.record.backup_id)


@app.command()
def check(
    *,
    data_dir: DataDirectory,
    source: BackupsDirectory,
    backup: Annotated[
        str, typer.Option(help="The backup that is in the database.")
    ],
    anchor: AnchorOption = None,
    person: PersonOption,
) -> None:
    """Compare the restored data with the backup, and show the packs again.

    The exit code is 1 when a person must look at something. After a repair,
    run the command again.
    """
    caller = build_caller(person, Role.ADMIN)
    with open_check_restored_use_case(data_dir, source) as use_case:
        result = use_case.execute(backup, caller, anchor)
    with open_restore_publication_use_case(data_dir) as use_case:
        faults = result.faults + use_case.execute(result.record.publication)
    for fault in faults:
        typer.echo(f"look at this: {fault}", err=True)
    if faults:
        raise typer.Exit(1)
    typer.echo("the restored data is complete", err=True)
