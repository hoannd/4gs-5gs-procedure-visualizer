"""Port to the place of the backups."""

from collections.abc import Mapping, Sequence
from contextlib import AbstractContextManager
from typing import NamedTuple, Protocol

from psim_core.model.audit import AuditAnchor
from psim_core.model.backup import (
    BackupHistory,
    BackupRecord,
    SavedDatabase,
    SavedFile,
    SavedPublication,
)


class FileCopy(NamedTuple):
    """What the copy of a file holds."""

    size: int
    sha256: str


class ForStoringBackups(Protocol):
    """Keep dumps of the databases, and one copy of each immutable file.

    Another program makes the dumps before, because it must have the version
    of the database server. They wait beside the backups.
    """

    def open(self) -> AbstractContextManager[None]:
        """Keep other backups away until the end.

        Raises:
            InputDataError: The place of the backups does not exist.
            TemporaryError: The disk is full, or it refuses a file.
        """
        ...

    def is_on_data_disk(self) -> bool:
        """Tell whether one broken disk takes the data and the backups."""
        ...

    def retrieve_history(self) -> BackupHistory:
        """Return the records of the older backups.

        Raises:
            InputDataError: This is not a place of backups.
        """
        ...

    def retrieve_waiting_anchor(self) -> AuditAnchor | None:
        """Return the end of the audit log just before the dump.

        The dump has this event. An anchor from after the dump could name an
        event that a restored database does not have.

        Raises:
            InputDataError: No complete dump waits.
        """
        ...

    def describe_waiting_dumps(self) -> Sequence[SavedDatabase]:
        """Return the dumps that wait, with their hashes.

        Raises:
            InputDataError: The dump of the PSIM database is not there.
        """
        ...

    def retrieve_publication(self) -> SavedPublication | None:
        """Return what the viewers see now, or None before that."""
        ...

    def list_data_files(self) -> Mapping[str, int]:
        """Return the size of each file that a backup needs."""
        ...

    def list_copies(self) -> Mapping[str, int]:
        """Return the size of each file that the backups have."""
        ...

    def copy_file(self, path: str) -> FileCopy | None:
        """Copy a file of the data directory, and replace an older copy.

        Returns:
            None when the file is gone, because somebody deleted its trace.
        """
        ...

    def compute_dump_hash(self, backup_id: str, database: str) -> str | None:
        """Return the SHA-256 of a dump, or None when it is gone."""
        ...

    def compute_data_hash(self, path: str) -> str | None:
        """Return the SHA-256 of a file of the data directory, or None."""
        ...

    def restore_file(self, file: SavedFile) -> bool:
        """Put the copy of a file into the data directory.

        Returns:
            False when the copy is gone or damaged. Then nothing changes.
        """
        ...

    def store(self, record: BackupRecord) -> None:
        """Close a backup: the waiting dumps and the record get its name."""
        ...

    def remove_backup(self, backup_id: str) -> None:
        """Delete the dumps and the record of one backup."""
        ...

    def remove_copy(self, path: str) -> None:
        """Delete the copy of a file."""
        ...
