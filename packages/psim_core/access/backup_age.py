"""When the last backup is too old (SAD G.2.4)."""

from datetime import datetime, timedelta
from typing import Final, NamedTuple

# Action of the event that a backup writes after its record.
CLOSE_BACKUP: Final = "close_backup"
# A backup each day, and two hours for a run that takes longer.
BACKUP_AGE_MAX: Final = timedelta(hours=26)


class BackupAge(NamedTuple):
    """How long the data has no new backup."""

    # None when there was no backup yet.
    last_backup_at: datetime | None
    # Since the last backup, or since the first event of the audit log.
    age: timedelta

    @property
    def is_too_old(self) -> bool:
        """Tell whether a person must look at the backups."""
        return self.age > BACKUP_AGE_MAX

    @property
    def hours(self) -> int:
        """Return the full hours of the age."""
        return self.age // timedelta(hours=1)
