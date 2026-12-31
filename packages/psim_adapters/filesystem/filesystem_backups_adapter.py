"""Backups on a disk that the server has mounted (SAD G.2.4).

The place of the backups has three directories:

    waiting/         the dumps that the service `backup-database` just made
    backups/<name>/  the dumps and the record of one backup
    files/           one copy of each file of the data directory
"""

import hashlib
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager, suppress
from pathlib import Path, PurePosixPath
from typing import Final

from pydantic import ValidationError

from psim_adapters.filesystem.atomic_store import AtomicStore
from psim_core.access.ports.for_storing_backups import FileCopy
from psim_core.model.artifact_paths import (
    CURRENT_FILE_PATH,
    EVIDENCE_INDEX_PATH,
    UPLOADS_DIRECTORY,
)
from psim_core.model.audit import AuditAnchor
from psim_core.model.backup import (
    BackupHistory,
    BackupRecord,
    SavedDatabase,
    SavedFile,
    SavedPublication,
)
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    TemporaryError,
)
from psim_core.model.evidence_pack import EvidenceIndex
from psim_core.model.publication import CurrentPublication

# The rest of the data directory can be made again, or it holds keys. The keys
# and their backup are a part of R2, and the secrets of the pseudonyms may
# never be in a backup (ADR-PSIM-054).
_SAVED_AREAS: Final = ("vault", "packs")

_BACKUPS: Final = PurePosixPath("backups")
_FILES: Final = PurePosixPath("files")
_WAITING: Final = "waiting"
_RECORD_FILE: Final = "record.json"
_DUMP_SUFFIX: Final = ".dump"
_MAIN_DATABASE: Final = "psim"
# The service writes this file last, so it also says that the dumps are
# complete.
_ANCHOR_FILE: Final = "audit-anchor"
_NO_DUMP: Final = (
    "no complete dump of the database waits; start the backup with "
    "`docker compose run --rm backup`"
)


class FilesystemBackupsAdapter:
    """Adapter of ForStoringBackups."""

    def __init__(self, data_dir: Path, target: Path) -> None:
        """Use the data directory, such as `/data`, and another disk."""
        self._data_dir = data_dir
        self._target = target
        self._store = AtomicStore(target)
        self._data = AtomicStore(data_dir)

    @contextmanager
    def open(self) -> Iterator[None]:
        """Keep other backups away until the end."""
        # A new directory here would hide that the disk is not mounted.
        if not self._target.is_dir():
            raise InputDataError(f"{self._target} is not a directory")
        try:
            for path in (_BACKUPS, _FILES):
                # The copies have real traces.
                self._store.resolve(path).mkdir(mode=0o700, exist_ok=True)
            with self._store.lock(_BACKUPS):
                self._store.remove_abandoned()
                yield
        except OSError as err:
            raise TemporaryError(
                f"the backup stopped: {err.strerror}: {err.filename}"
            ) from err

    def is_on_data_disk(self) -> bool:
        """Compare the file systems. The container has only parts of /data."""
        vault = self._data_dir / _SAVED_AREAS[0]
        return vault.stat().st_dev == self._target.stat().st_dev

    def retrieve_history(self) -> BackupHistory:
        """Read the record of each backup."""
        records, unreadable = [], []
        root = self._store.resolve(_BACKUPS)
        if not root.is_dir():
            raise InputDataError(f"{self._target} has no {_BACKUPS}/")
        for directory in sorted(root.iterdir()):
            try:
                records.append(
                    BackupRecord.from_json(
                        (directory / _RECORD_FILE).read_bytes()
                    )
                )
            except FileNotFoundError, NotADirectoryError, InputDataError:
                unreadable.append(directory.name)
        return BackupHistory(tuple(records), tuple(unreadable))

    def retrieve_waiting_anchor(self) -> AuditAnchor | None:
        """Read `<seq>:<hash>`. The file is empty when the log is."""
        try:
            text = (self._target / _WAITING / _ANCHOR_FILE).read_text("ascii")
        except FileNotFoundError:
            raise InputDataError(_NO_DUMP) from None
        if not text.strip():
            return None
        seq, _, digest = text.strip().partition(":")
        try:
            return AuditAnchor(seq=int(seq), hash=digest)
        except ValidationError, ValueError:
            raise InputDataError(
                f"the file {_ANCHOR_FILE} is not <seq>:<hash>"
            ) from None

    def describe_waiting_dumps(self) -> Sequence[SavedDatabase]:
        """Compute the hash of each dump."""
        dumps = tuple(
            SavedDatabase(
                name=path.stem,
                size=path.stat().st_size,
                sha256=_compute_hash(path),
            )
            for path in self._list_waiting_dumps()
        )
        if _MAIN_DATABASE not in {dump.name for dump in dumps}:
            raise InputDataError(_NO_DUMP)
        return dumps

    def retrieve_publication(self) -> SavedPublication | None:
        """Read the two pointers of the publish root."""
        try:
            index = (self._data_dir / EVIDENCE_INDEX_PATH).read_bytes()
            current = (self._data_dir / CURRENT_FILE_PATH).read_bytes()
        except FileNotFoundError:
            return None
        return SavedPublication(
            current=CurrentPublication.from_json(current),
            index=EvidenceIndex.from_json(index),
        )

    def list_data_files(self) -> Mapping[str, int]:
        """Walk through the vault and the packs, without the uploads."""
        found: dict[str, int] = {}
        for area in _SAVED_AREAS:
            if not (self._data_dir / area).is_dir():
                raise InputDataError(f"{self._data_dir} has no {area}/")
            found.update(_list_files(self._data_dir, PurePosixPath(area)))
        return found

    def list_copies(self) -> Mapping[str, int]:
        """Walk through the copies."""
        root = self._store.resolve(_FILES)
        return dict(_list_files(root, PurePosixPath()))

    def copy_file(self, path: str) -> FileCopy | None:
        """Copy a file. The hash is that of the bytes in the copy."""
        source = self._data_dir / path
        place = _FILES / path
        try:
            digest = self._store.copy_with_hash(place, source)
        except FileNotFoundError:
            if source.exists():
                raise
            return None
        return FileCopy(self._store.resolve(place).stat().st_size, digest)

    def compute_dump_hash(self, backup_id: str, database: str) -> str | None:
        """Read a dump of a closed backup."""
        name = f"{database}{_DUMP_SUFFIX}"
        return _compute_hash_if_there(
            self._store.resolve(_BACKUPS / backup_id / name)
        )

    def compute_data_hash(self, path: str) -> str | None:
        """Read a file of the data directory."""
        return _compute_hash_if_there(self._data.resolve(PurePosixPath(path)))

    def restore_file(self, file: SavedFile) -> bool:
        """Copy a file back. One that is there already stays."""
        if self.compute_data_hash(file.path) == file.sha256:
            return True
        source = self._store.resolve(_FILES / file.path)
        if not source.is_file():
            return False
        try:
            self._data.copy_with_hash(
                PurePosixPath(file.path), source, file.sha256
            )
        except ConflictError:
            return False
        except OSError as err:
            raise TemporaryError(
                f"the restoration stopped: {err.strerror}: {err.filename}"
            ) from err
        return True

    def store(self, record: BackupRecord) -> None:
        """Move the dumps to the record. Both appear in one operation."""
        with self._store.write_directory(
            _BACKUPS / record.backup_id
        ) as directory:
            for dump in self._list_waiting_dumps():
                dump.rename(directory / dump.name)
            (directory / _RECORD_FILE).write_bytes(record.to_json())
        # The next backup must not take this anchor for its own.
        (self._target / _WAITING / _ANCHOR_FILE).unlink()

    def remove_backup(self, backup_id: str) -> None:
        """Delete the directory of a backup."""
        self._store.remove(_BACKUPS / backup_id)

    def remove_copy(self, path: str) -> None:
        """Delete a file, and the directories that are empty then."""
        root = self._store.resolve(_FILES)
        place = root / path
        place.unlink(missing_ok=True)
        with suppress(OSError):
            for parent in place.relative_to(root).parents[:-1]:
                (root / parent).rmdir()

    def _list_waiting_dumps(self) -> Sequence[Path]:
        return sorted((self._target / _WAITING).glob(f"*{_DUMP_SUFFIX}"))


def _list_files(root: Path, start: PurePosixPath) -> Iterator[tuple[str, int]]:
    for directory, subdirectories, names in (root / start).walk(
        on_error=_raise_unless_gone
    ):
        place = PurePosixPath(directory.relative_to(root))
        # A name with a dot is the work of a running program.
        subdirectories[:] = [
            name
            for name in subdirectories
            if not name.startswith(".") and place / name != UPLOADS_DIRECTORY
        ]
        for name in names:
            if name.startswith("."):
                continue
            # Somebody can delete a trace at this moment.
            with suppress(FileNotFoundError):
                yield str(place / name), (directory / name).stat().st_size


def _raise_unless_gone(err: OSError) -> None:
    if not isinstance(err, FileNotFoundError):
        raise err


def _compute_hash_if_there(path: Path) -> str | None:
    try:
        return _compute_hash(path)
    except FileNotFoundError:
        return None


def _compute_hash(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()
