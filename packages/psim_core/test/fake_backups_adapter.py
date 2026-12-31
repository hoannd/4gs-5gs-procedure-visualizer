import hashlib
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager

from psim_core.access.ports.for_storing_backups import FileCopy
from psim_core.model.audit import AuditAnchor
from psim_core.model.backup import (
    BackupHistory,
    BackupRecord,
    SavedDatabase,
    SavedFile,
    SavedPublication,
)

_DUMP = b"dump"


class FakeBackupsAdapter:
    """The data directory and the backups in memory."""

    def __init__(self) -> None:
        self.data: dict[str, bytes] = {}
        self.copies: dict[str, bytes] = {}
        self.records: dict[str, BackupRecord] = {}
        self.unreadable: tuple[str, ...] = ()
        self.anchor: AuditAnchor | None = None
        self.publication: SavedPublication | None = None
        self.damaged_dumps: set[str] = set()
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
        return [
            SavedDatabase(name="psim", size=len(_DUMP), sha256=_hash(_DUMP))
        ]

    def retrieve_publication(self) -> SavedPublication | None:
        return self.publication

    def list_data_files(self) -> Mapping[str, int]:
        return {path: len(data) for path, data in self.data.items()}

    def list_copies(self) -> Mapping[str, int]:
        return {path: len(data) for path, data in self.copies.items()}

    def copy_file(self, path: str) -> FileCopy | None:
        if path in self.deleted:
            return None
        data = self.data[path]
        self.copies[path] = data
        return FileCopy(len(data), _hash(data))

    def compute_dump_hash(self, backup_id: str, database: str) -> str | None:
        del database
        return _hash(b"" if backup_id in self.damaged_dumps else _DUMP)

    def compute_data_hash(self, path: str) -> str | None:
        return _hash(self.data[path]) if path in self.data else None

    def restore_file(self, file: SavedFile) -> bool:
        copy = self.copies.get(file.path)
        if copy is None or _hash(copy) != file.sha256:
            return False
        self.data[file.path] = copy
        return True

    def store(self, record: BackupRecord) -> None:
        self.records[record.backup_id] = record

    def remove_backup(self, backup_id: str) -> None:
        del self.records[backup_id]

    def remove_copy(self, path: str) -> None:
        del self.copies[path]


def _hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
