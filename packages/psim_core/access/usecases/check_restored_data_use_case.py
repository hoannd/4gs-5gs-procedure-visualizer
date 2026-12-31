"""Check a restored server before the users come back (figure G2-2)."""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import NamedTuple

from psim_core.access.audit_chain import check_chain
from psim_core.access.ports.for_storing_backups import ForStoringBackups
from psim_core.access.usecases.restore_files_use_case import find_record
from psim_core.model.access import Action
from psim_core.model.artifact_paths import get_pack_directory
from psim_core.model.audit import (
    AuditAnchor,
    AuditObject,
    AuditQuery,
    Caller,
)
from psim_core.model.backup import BackupRecord
from psim_core.model.errors import ConflictError
from psim_core.model.vocabulary import AuditObjectKind, TraceStatus
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_traces import ForStoringTraces


class RestoredData(NamedTuple):
    """The backup, and what a person must look at."""

    record: BackupRecord
    faults: tuple[str, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class RestoredStores:
    """The stores that must fit together."""

    backups: ForStoringBackups
    events: ForStoringAuditEvents
    entries: ForStoringCatalogEntries
    traces: ForStoringTraces
    artifacts: ForStoringArtifacts


class CheckRestoredDataUseCase:
    """Compare the files, the database and the audit log with a backup."""

    def __init__(self, stores: RestoredStores, guard: AccessGuard) -> None:
        """Take the stores and the policy."""
        self._stores = stores
        self._guard = guard

    def execute(
        self, backup_id: str, caller: Caller, anchor: AuditAnchor | None = None
    ) -> RestoredData:
        """Return the faults, and write the restoration into the audit log.

        Args:
            backup_id: The backup that is in the database now.
            caller: The operator.
            anchor: The end of the audit log from a place outside PSIM. Who
                can change the backup can also change the anchor in it.

        Raises:
            AccessDeniedError: The caller is not an Admin.
            NotFoundError: There is no such backup.
            ConflictError: People have used PSIM since the restoration.
        """
        target = AuditObject(kind=AuditObjectKind.SYSTEM, object_id=backup_id)
        requester = self._guard.check(caller, Action.RESTORE_DATA, target)
        record = find_record(self._stores.backups.retrieve_history(), backup_id)
        self._check_unused(target)
        faults = [
            *self._list_audit_faults(record, anchor),
            *self._list_file_faults(record),
            *self._list_catalog_faults(),
        ]
        self._guard.record(
            requester,
            Action.RESTORE_DATA,
            target,
            details={"faults": len(faults)},
        )
        return RestoredData(record, tuple(faults))

    def _check_unused(self, target: AuditObject) -> None:
        # The next step shows the packs of the backup again. That would undo
        # what people published since then.
        events = self._stores.events
        restored = events.retrieve_newest(
            AuditQuery(
                action=Action.RESTORE_DATA.value,
                object_id=target.object_id,
                limit=1,
            )
        )
        newest = events.retrieve_newest(AuditQuery(limit=1))
        if restored and restored[0].seq != newest[0].seq:
            raise ConflictError(
                "people have used PSIM since this restoration; "
                "nothing was changed"
            )

    def _list_audit_faults(
        self, record: BackupRecord, outside: AuditAnchor | None
    ) -> Iterator[str]:
        anchors = {record.audit_anchor, outside} - {None}
        faults = dict.fromkeys(
            item.describe()
            for anchor in anchors or {None}
            for item in check_chain(
                self._stores.events.retrieve_all(), anchor
            ).breaks
        )
        for text in faults:
            yield f"audit log: {text}"

    def _list_file_faults(self, record: BackupRecord) -> Iterator[str]:
        for file in record.files:
            digest = self._stores.backups.compute_data_hash(file.path)
            if digest is None:
                yield f"{file.path} is missing"
            elif digest != file.sha256:
                yield f"{file.path} is damaged"

    def _list_catalog_faults(self) -> Iterator[str]:
        stores = self._stores
        for trace in stores.entries.retrieve_traces():
            if (
                trace.status is not TraceStatus.PURGED
                and not stores.traces.exists(trace.trace_id)
            ):
                yield f"the files of the trace {trace.trace_id} are missing"
            for pack in stores.entries.retrieve_packs(trace.trace_id):
                if not stores.artifacts.exists(
                    get_pack_directory(pack.pack_id)
                ):
                    yield f"the files of the pack {pack.pack_id} are missing"
