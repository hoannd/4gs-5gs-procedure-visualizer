"""Bring the files of a backup to a new server (SAD G.2.4)."""

from typing import NamedTuple

from psim_core.access.ports.for_storing_backups import ForStoringBackups
from psim_core.model.backup import BackupHistory, BackupRecord
from psim_core.model.errors import InputDataError, NotFoundError


class RestoredFiles(NamedTuple):
    """The backup, and what it could not give back."""

    record: BackupRecord
    lost_files: tuple[str, ...]


class RestoreFilesUseCase:
    """Check the dumps, and copy the traces and the packs.

    There is no audit log yet: another program loads the database after this.
    `CheckRestoredDataUseCase` writes the event.
    """

    def __init__(self, backups: ForStoringBackups) -> None:
        """Take the place of the backups."""
        self._backups = backups

    def execute(self, backup_id: str | None = None) -> RestoredFiles:
        """Copy the files of a backup, or of the newest one.

        A second run continues a run that stopped.

        Raises:
            NotFoundError: There is no such backup.
            InputDataError: A dump or the newest record is damaged, or the
                data directory has files of another server.
            TemporaryError: The disk is full or refuses a file.
        """
        record = find_record(self._backups.retrieve_history(), backup_id)
        for database in record.databases:
            digest = self._backups.compute_dump_hash(
                record.backup_id, database.name
            )
            if digest != database.sha256:
                raise InputDataError(
                    f"the dump of {database.name} in the backup "
                    f"{record.backup_id} is damaged; take an older backup"
                )
        saved = {file.path for file in record.files}
        if foreign := sorted(self._backups.list_data_files().keys() - saved):
            raise InputDataError(
                f"the data directory has files that the backup "
                f"{record.backup_id} does not have, such as {foreign[0]}; "
                "restore to an empty server"
            )
        return RestoredFiles(
            record,
            tuple(
                file.path
                for file in record.files
                if not self._backups.restore_file(file)
            ),
        )


def find_record(history: BackupHistory, backup_id: str | None) -> BackupRecord:
    """Return a backup by its name, or the newest one.

    Raises:
        NotFoundError: There is no such backup.
        InputDataError: The record is damaged. Without a name, a person must
            choose, because the older backups have less data.
    """
    name = backup_id or max(
        (*history.unreadable, *(item.backup_id for item in history.records)),
        default=None,
    )
    if name is None:
        raise NotFoundError("there is no backup")
    if name in history.unreadable:
        raise InputDataError(
            f"the record of the backup {name} is not readable; name another "
            "backup"
        )
    for record in history.records:
        if record.backup_id == name:
            return record
    raise NotFoundError(f"there is no backup {name}")
