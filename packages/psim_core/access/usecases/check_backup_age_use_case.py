"""Tell whether the daily backup still runs (SAD G.2.4)."""

from datetime import datetime

from psim_core.access.backup_age import CLOSE_BACKUP, BackupAge
from psim_core.model.audit import AuditEvent, AuditQuery
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents


class CheckBackupAgeUseCase:
    """Look for the last backup in the audit log.

    The worker and the API do not see the disk of the backups.
    """

    def __init__(
        self, events: ForStoringAuditEvents, time: ForReadingTime
    ) -> None:
        """Take the audit log and the clock."""
        self._events = events
        self._time = time

    def execute(self) -> BackupAge | None:
        """Return the age, or None when nobody has used PSIM yet."""
        now = self._time.read()
        query = AuditQuery(action=CLOSE_BACKUP, limit=1)
        for event in self._events.retrieve_newest(query):
            at = _read_time(event)
            return BackupAge(last_backup_at=at, age=now - at)
        # The first event, which has the number 1.
        for event in self._events.retrieve_newest(
            AuditQuery(before=2, limit=1)
        ):
            return BackupAge(last_backup_at=None, age=now - _read_time(event))
        return None


def _read_time(event: AuditEvent) -> datetime:
    return datetime.fromisoformat(str(event.content["at"]))
