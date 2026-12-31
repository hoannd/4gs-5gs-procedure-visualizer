"""Which backups stay (SAD G.2.2, table G2-4)."""

from collections.abc import Hashable, Iterable
from typing import NamedTuple

from psim_core.model.backup import BackupRecord


class BackupLimits(NamedTuple):
    """How many days and how many months keep a backup."""

    days: int = 30
    months: int = 12


def choose_kept(
    records: Iterable[BackupRecord], limits: BackupLimits
) -> frozenset[str]:
    """Return the names of the backups that stay.

    The newest backup of a day or of a month stands for it. Only days and
    months that have a backup count. So nothing gets too old while the
    backups do not run.
    """
    days: dict[Hashable, str] = {}
    months: dict[Hashable, str] = {}
    # The names have the order of the times, and they are in UTC.
    for name in sorted((item.backup_id for item in records), reverse=True):
        if len(days) < limits.days:
            days.setdefault(name[:8], name)
        if len(months) < limits.months:
            months.setdefault(name[:6], name)
    return frozenset(days.values()) | frozenset(months.values())
