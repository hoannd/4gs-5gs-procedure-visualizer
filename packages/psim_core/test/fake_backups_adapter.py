import hashlib
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager

from psim_core.access.ports.for_storing_backups import FileCopy
from psim_core.model.audit import AuditAnchor
from psim_core.model.backup import BackupHistory, BackupRecord, SavedDatabase


class FakeBackupsAdapter:
    """The data directory and the backups in memory."""

    def __init__(self) -> None:
        self.data: dict[str, bytes] = {}
        self.copies: dict[str, bytes] = {}
        self.records: dict[str, BackupRecord] = {}
        self.unreadable: tuple[str, ...] = ()
        self.anchor: AuditAnchor | None = None
        # Files that somebody deletes between the list and the copy.
        self.deleted: set[str] = set()

    @contextmanager
    def open(self) -> Iterator[None]:
        yield

    def is_on_data_disk(self) -> bool:
        return False

    def retrieve_history(self) -> BackupHistory:
        return BackupHistory(
            tuple(record for _, record in sorted(self.records.items())),
            self.unreadable,
        )

    def retrieve_waiting_anchor(self) -> AuditAnchor | None:
        return self.anchor

    def describe_waiting_dumps(self) -> Sequence[SavedDatabase]:
        return [SavedDatabase(name="psim", size=1, sha256="0" * 64)]

    def list_data_files(self) -> Mapping[str, int]:
        return {path: len(data) for path, data in self.data.items()}

    def list_copies(self) -> Mapping[str, int]:
        return {path: len(data) for path, data in self.copies.items()}

    def copy_file(self, path: str) -> FileCopy | None:
        if path in self.deleted:
            return None
        data = self.data[path]
        self.copies[path] = data
        return FileCopy(len(data), hashlib.sha256(data).hexdigest())

    def store(self, record: BackupRecord) -> None:
        self.records[record.backup_id] = record

    def remove_backup(self, backup_id: str) -> None:
        del self.records[backup_id]

    def remove_copy(self, path: str) -> None:
        del self.copies[path]
