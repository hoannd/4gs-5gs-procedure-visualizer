"""The warning of the worker, with a clock that the test sets."""

import logging
from datetime import timedelta

import pytest

from psim_core.access.backup_age import CLOSE_BACKUP
from psim_core.access.usecases.check_backup_age_use_case import (
    CheckBackupAgeUseCase,
)
from psim_core.test.audit_samples import NOW, build_entry
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_worker.backup_alarm import warn_about_old_backup


@pytest.mark.parametrize("action", [CLOSE_BACKUP, "upload_trace"])
def test_given_time_without_backup_when_asked_then_warning_after_26_hours(
    caplog: pytest.LogCaptureFixture, action: str
) -> None:
    # Without a backup, the time starts with the first use of PSIM.
    log = FakeAuditEventsAdapter()
    log.store(build_entry(action=action))
    time = FakeTimeAdapter(NOW + timedelta(hours=25))
    use_case = CheckBackupAgeUseCase(log, time)

    warn_about_old_backup(use_case)
    assert caplog.records == []

    time.now = NOW + timedelta(hours=27)
    warn_about_old_backup(use_case)
    (record,) = caplog.records
    assert record.levelno == logging.ERROR
    assert record.getMessage().startswith("no new backup")

    log.store(build_entry(action=CLOSE_BACKUP, at=time.now))
    warn_about_old_backup(use_case)
    assert len(caplog.records) == 1


def test_given_new_server_when_asked_then_no_warning(
    caplog: pytest.LogCaptureFixture,
) -> None:
    warn_about_old_backup(
        CheckBackupAgeUseCase(FakeAuditEventsAdapter(), FakeTimeAdapter(NOW))
    )

    assert caplog.records == []
