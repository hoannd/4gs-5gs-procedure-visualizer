"""Commands `psim backup` and `psim backup-age`."""

from pathlib import Path
from typing import Annotated

import typer

from psim_adapters.pipeline_factory import (
    open_backup_age_use_case,
    open_backup_use_case,
)
from psim_cli.caller_options import PersonOption, build_caller
from psim_cli.stage_commands import DataDirectory
from psim_core.access.backup_rotation import BackupLimits
from psim_core.access.usecases.back_up_data_use_case import BackupResult
from psim_core.model.vocabulary import Role


def back_up(
    *,
    data_dir: DataDirectory,
    target: Annotated[
        Path,
        typer.Argument(help="Directory of the backups, on another disk."),
    ],
    keep_days: Annotated[
        int,
        typer.Option(
            min=1,
            envvar="PSIM_RETENTION_BACKUP_DAYS",
            help="Number of days that keep their newest backup.",
        ),
    ] = 30,
    keep_months: Annotated[
        int,
        typer.Option(
            min=1,
            envvar="PSIM_RETENTION_BACKUP_MONTHS",
            help="Number of months that keep their newest backup.",
        ),
    ] = 12,
    person: PersonOption,
) -> None:
    """Close a backup around the dumps in TARGET/waiting.

    On a server, start it with `docker compose run --rm backup`, which makes
    the dumps first. The output is the name of the backup and the anchor of
    the audit log: send this line to a place outside PSIM. The exit code is 1
    when the backup is there but a person must look at something.
    """
    caller = build_caller(person, Role.ADMIN)
    limits = BackupLimits(days=keep_days, months=keep_months)
    with open_backup_use_case(data_dir, target) as use_case:
        result = use_case.execute(limits, caller)
    record = result.record
    anchor = record.audit_anchor
    typer.echo(_describe(result), err=True)
    typer.echo(
        f"{record.backup_id} "
        + (f"{anchor.seq}:{anchor.hash}" if anchor else "-")
    )
    if result.is_on_data_disk:
        typer.echo(
            "the backups are on the disk of the data: one broken disk takes "
            "both",
            err=True,
        )
    for fault in record.faults:
        typer.echo(f"look at this: {fault}", err=True)
    if record.faults:
        raise typer.Exit(1)


def show_backup_age() -> None:
    """Tell when the last backup ended, for a monitoring system.

    The exit code is 1 when that is more than 26 hours ago.
    """
    with open_backup_age_use_case() as use_case:
        result = use_case.execute()
    if result is None:
        typer.echo("there is no data yet")
        return
    last = result.last_backup_at
    typer.echo(
        f"last backup: {last.isoformat(timespec='seconds')}, "
        f"{result.hours} hours ago"
        if last
        else f"no backup in {result.hours} hours of use"
    )
    if result.is_too_old:
        raise typer.Exit(1)


def _describe(result: BackupResult) -> str:
    record = result.record
    names = ", ".join(item.name for item in record.databases)
    new = record.new_files
    size = sum(file.size for file in new)
    return "\n".join(
        (
            f"databases: {names}",
            f"files: {len(record.files)}, of these {len(new)} new with "
            f"{size} bytes",
            f"old backups deleted: {len(result.removed_backups)}",
        )
    )
