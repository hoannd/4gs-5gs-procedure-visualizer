"""Save what PSIM cannot compute again (SAD G.2.4)."""

from collections.abc import Iterator, Mapping
from typing import NamedTuple

from psim_core.access.audit_chain import check_chain
from psim_core.access.backup_age import CLOSE_BACKUP
from psim_core.access.backup_rotation import BackupLimits, choose_kept
from psim_core.access.ports.for_storing_backups import ForStoringBackups
from psim_core.model.access import Action
from psim_core.model.audit import AuditAnchor, AuditObject, Caller
from psim_core.model.backup import (
    BackupHistory,
    BackupRecord,
    SavedFile,
    build_backup_id,
)
from psim_core.model.errors import ConflictError, InputDataError
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents


class BackupResult(NamedTuple):
    """A closed backup, and what left the place of the backups."""

    record: BackupRecord
    removed_backups: tuple[str, ...]
    is_on_data_disk: bool


class BackUpDataUseCase:
    """Close a backup around the dumps that wait, and drop the old ones."""

    def __init__(
        self,
        backups: ForStoringBackups,
        events: ForStoringAuditEvents,
        guard: AccessGuard,
        time: ForReadingTime,
    ) -> None:
        """Take the place of the backups, the audit log and the clock."""
        self._backups = backups
        self._events = events
        self._guard = guard
        self._time = time

    def execute(self, limits: BackupLimits, caller: Caller) -> BackupResult:
        """Copy the new files, and write the record.

        The dumps are older than the copies. So a dump names only files that
        the backup has, except those of a trace that somebody deleted.

        Raises:
            AccessDeniedError: The caller is not an Admin.
            InputDataError: No dump waits, or a limit is below 1.
            ConflictError: A backup has this second already.
            TemporaryError: The disk of the backups is full or refuses a file.
        """
        if min(limits) < 1:
            raise InputDataError("keep the backups of at least 1 day and month")
        started_at = self._time.read()
        backup_id = build_backup_id(started_at)
        target = AuditObject(kind=AuditObjectKind.SYSTEM, object_id=backup_id)
        requester = self._guard.check(caller, Action.BACK_UP_DATA, target)
        with self._backups.open():
            history = self._backups.retrieve_history()
            if backup_id in {item.backup_id for item in history.records}:
                raise ConflictError(f"the backup {backup_id} exists already")
            anchor = self._backups.retrieve_waiting_anchor()
            databases = tuple(self._backups.describe_waiting_dumps())
            faults = [
                *self._list_audit_faults(history, anchor),
                *(
                    f"the record of the backup {name} is not readable, so no "
                    "old backup was deleted"
                    for name in history.unreadable
                ),
            ]
            # First: the copy leaves the server, and nobody can take it back.
            self._guard.record(requester, Action.BACK_UP_DATA, target)
            files = tuple(self._copy_files(history, faults))
            record = BackupRecord(
                backup_id=backup_id,
                started_at=started_at,
                finished_at=self._time.read(),
                audit_anchor=anchor,
                databases=databases,
                files=files,
                publication=self._backups.retrieve_publication(),
                faults=tuple(faults),
            )
            self._backups.store(record)
            # The other event does not tell that the backup is complete.
            self._guard.record(requester, CLOSE_BACKUP, target)
            removed = (
                ()
                if history.unreadable
                else self._rotate(history, record, limits)
            )
            return BackupResult(
                record, removed, self._backups.is_on_data_disk()
            )

    def _list_audit_faults(
        self, history: BackupHistory, anchor: AuditAnchor | None
    ) -> Iterator[str]:
        # The anchor of today comes from the log itself. Only an older one
        # shows that somebody cut the log or wrote it again since then.
        older = next(
            (
                item.audit_anchor
                for item in reversed(history.records)
                if item.audit_anchor is not None
            ),
            anchor,
        )
        report = check_chain(self._events.retrieve_all(), older)
        for item in report.breaks:
            yield f"audit log: {item.describe()}"

    def _copy_files(
        self, history: BackupHistory, faults: list[str]
    ) -> Iterator[SavedFile]:
        known = _map_known_files(history)
        copies = self._backups.list_copies()
        for path, size in sorted(self._backups.list_data_files().items()):
            older = known.get(path)
            if older is not None and copies.get(path) == older.size:
                if size != older.size:
                    # These files never change, so the copy is the good one.
                    faults.append(
                        f"{path} is not the file of the older backups, they "
                        "keep their copy"
                    )
                yield older.model_copy(update={"is_new": False})
                continue
            copy = self._backups.copy_file(path)
            if copy is not None:
                yield SavedFile(
                    path=path, size=copy.size, sha256=copy.sha256, is_new=True
                )

    def _rotate(
        self, history: BackupHistory, record: BackupRecord, limits: BackupLimits
    ) -> tuple[str, ...]:
        records = (*history.records, record)
        kept = choose_kept(records, limits) | {record.backup_id}
        removed = tuple(
            item.backup_id for item in records if item.backup_id not in kept
        )
        for name in removed:
            self._backups.remove_backup(name)
        # Also the copies of a run that stopped before its record.
        needed = {
            file.path
            for item in records
            if item.backup_id in kept
            for file in item.files
        }
        for path in self._backups.list_copies():
            if path not in needed:
                self._backups.remove_copy(path)
        return removed


def _map_known_files(history: BackupHistory) -> Mapping[str, SavedFile]:
    return {file.path: file for item in history.records for file in item.files}
