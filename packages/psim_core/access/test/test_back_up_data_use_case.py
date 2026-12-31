"""Rules of a backup, without a disk."""

from datetime import UTC, datetime, timedelta

import pytest

from psim_core.access.backup_rotation import BackupLimits
from psim_core.access.usecases.back_up_data_use_case import (
    BackUpDataUseCase,
    BackupResult,
)
from psim_core.model.audit import AuditAnchor
from psim_core.model.errors import (
    AccessDeniedError,
    ConflictError,
    InputDataError,
)
from psim_core.model.vocabulary import Role
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.test.audit_samples import ENTRY, build_caller
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_backups_adapter import FakeBackupsAdapter
from psim_core.test.fake_reviewer_adapter import FakeReviewerAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter

ADMIN = build_caller(Role.ADMIN)
TRACE = "vault/t1/merged.pcapng"
PACK = "packs/p1/pack.json"


class Installation:
    """One backup a day, at the same hour."""

    def __init__(self) -> None:
        self.backups = FakeBackupsAdapter()
        self.backups.data = {TRACE: b"packets", PACK: b"{}"}
        self.log = FakeAuditEventsAdapter()
        self.log.store(ENTRY)
        self.time = FakeTimeAdapter(datetime(2026, 12, 1, 2, tzinfo=UTC))
        self.use_case = BackUpDataUseCase(
            self.backups,
            self.log,
            AccessGuard(
                self.log,
                self.time,
                ReviewerRule(FakeReviewerAdapter(), has_four_eyes=False),
            ),
            self.time,
        )

    def run(self, limits: BackupLimits | None = None) -> BackupResult:
        """Do what the two services do, and go to the next day."""
        end = self.log.events[-1]
        self.backups.anchor = AuditAnchor(seq=end.seq, hash=end.hash)
        result = self.use_case.execute(limits or BackupLimits(), ADMIN)
        self.time.now += timedelta(days=1)
        return result


@pytest.fixture
def installation() -> Installation:
    return Installation()


def _list_new(result: BackupResult) -> list[str]:
    return [file.path for file in result.record.new_files]


def test_given_second_backup_when_run_then_only_new_files(
    installation: Installation,
) -> None:
    end = installation.log.events[-1]
    first = installation.run().record
    installation.backups.data["packs/p2/pack.json"] = b"[]"
    second = installation.run()

    assert first.audit_anchor == AuditAnchor(seq=end.seq, hash=end.hash)
    assert [file.path for file in first.new_files] == [PACK, TRACE]
    assert _list_new(second) == ["packs/p2/pack.json"]
    assert len(second.record.files) == 3
    assert (first.faults, second.record.faults) == ((), ())
    start, event = (item.content for item in installation.log.events[-2:])
    assert start["action"] == "back_up_data"
    assert event["action"] == "close_backup"
    assert event["object_id"] == second.record.backup_id


@pytest.mark.parametrize("copy", [None, b"half"])
def test_given_lost_or_short_copy_when_run_then_copied_again(
    installation: Installation, copy: bytes | None
) -> None:
    installation.run()
    del installation.backups.copies[TRACE]
    if copy is not None:
        installation.backups.copies[TRACE] = copy

    assert _list_new(installation.run()) == [TRACE]


def test_given_copy_without_record_when_run_then_copied_again(
    installation: Installation,
) -> None:
    # A run that stopped before its record left it.
    installation.backups.copies[TRACE] = b"PACKETS"

    installation.run()

    assert installation.backups.copies[TRACE] == b"packets"


def test_given_changed_file_when_run_then_old_copy_stays(
    installation: Installation,
) -> None:
    installation.run()
    installation.backups.data[TRACE] = b""

    result = installation.run()

    assert installation.backups.copies[TRACE] == b"packets"
    assert result.record.faults == (
        f"{TRACE} is not the file of the older backups, they keep their copy",
    )


def test_given_deleted_trace_when_backups_rotate_then_copy_goes(
    installation: Installation,
) -> None:
    limits = BackupLimits(days=2, months=1)
    first = installation.run(limits).record.backup_id
    installation.backups.deleted.add(TRACE)
    del installation.backups.copies[TRACE]
    assert TRACE not in {
        file.path for file in installation.run(limits).record.files
    }
    installation.backups.copies[TRACE] = b"packets"
    del installation.backups.data[TRACE]

    result = installation.run(limits)

    assert result.removed_backups == (first,)
    assert list(installation.backups.copies) == [PACK]


def test_given_unreadable_record_when_run_then_nothing_deleted(
    installation: Installation,
) -> None:
    limits = BackupLimits(days=1, months=1)
    installation.run(limits)
    installation.backups.unreadable = ("damaged",)

    result = installation.run(limits)

    assert result.removed_backups == ()
    assert len(installation.backups.records) == 2
    assert "damaged is not readable" in result.record.faults[0]


def test_given_cut_log_when_run_then_older_anchor_shows_it(
    installation: Installation,
) -> None:
    installation.run()
    installation.run()
    # The chain of the rest is correct, and its own end is a good anchor.
    del installation.log.events[2:]

    result = installation.run()

    assert result.record.faults == (
        "audit log: event 3 is not the event of the anchor",
    )


def test_given_wrong_call_when_run_then_nothing_saved(
    installation: Installation,
) -> None:
    use_case = installation.use_case
    with pytest.raises(AccessDeniedError):
        use_case.execute(BackupLimits(), build_caller(Role.TRACE_CUSTODIAN))
    with pytest.raises(InputDataError, match="at least 1"):
        use_case.execute(BackupLimits(days=0), ADMIN)
    assert installation.backups.records == {}

    installation.run()
    installation.time.now -= timedelta(days=1)
    with pytest.raises(ConflictError, match="exists already"):
        installation.run()
