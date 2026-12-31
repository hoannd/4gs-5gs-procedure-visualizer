"""Which backups stay (table G2-4)."""

from datetime import UTC, datetime, timedelta

from psim_core.access.backup_rotation import BackupLimits, choose_kept
from psim_core.model.backup import (
    BackupRecord,
    SavedDatabase,
    build_backup_id,
)

LIMITS = BackupLimits(days=3, months=2)


def _build_record(at: datetime) -> BackupRecord:
    return BackupRecord(
        backup_id=build_backup_id(at),
        started_at=at,
        finished_at=at,
        audit_anchor=None,
        databases=(SavedDatabase(name="psim", size=1, sha256="0" * 64),),
        files=(),
    )


def _choose(*times: datetime) -> list[str]:
    return sorted(choose_kept(map(_build_record, times), LIMITS))


def test_given_year_of_backups_when_chosen_then_last_days_and_months() -> None:
    first = datetime(2026, 1, 1, 2, tzinfo=UTC)

    kept = _choose(*(first + timedelta(days=day) for day in range(120)))

    # The last day is April 30, which stands for its month too.
    assert kept == [
        "20260331T020000Z",
        "20260428T020000Z",
        "20260429T020000Z",
        "20260430T020000Z",
    ]


def test_given_two_on_one_day_when_chosen_then_newest() -> None:
    day = datetime(2026, 5, 4, 2, tzinfo=UTC)

    assert _choose(day, day + timedelta(hours=1)) == ["20260504T030000Z"]


def test_given_long_pause_when_chosen_then_old_ones_stay() -> None:
    old = datetime(2025, 1, 1, 2, tzinfo=UTC)

    kept = _choose(old, old + timedelta(days=1), old + timedelta(days=500))

    assert len(kept) == 3
