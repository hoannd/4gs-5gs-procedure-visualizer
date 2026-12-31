"""Rules of a restoration, without a disk."""

from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest

from psim_core.access.usecases.check_restored_data_use_case import (
    CheckRestoredDataUseCase,
    RestoredStores,
)
from psim_core.access.usecases.restore_files_use_case import (
    RestoreFilesUseCase,
)
from psim_core.model.audit import AuditAnchor
from psim_core.model.backup import BackupRecord, SavedFile
from psim_core.model.errors import (
    AccessDeniedError,
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.vocabulary import Role
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.test.audit_samples import ENTRY, build_caller
from psim_core.test.catalog_samples import TRACE
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_backups_adapter import FakeBackupsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_reviewer_adapter import FakeReviewerAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.fake_traces_adapter import FakeTracesAdapter

ADMIN = build_caller(Role.ADMIN)
NOW = datetime(2026, 12, 1, 2, tzinfo=UTC)
OLD, NEW = "20261130T020000Z", "20261201T020000Z"
FILE = "vault/t1/merged.pcapng"
OTHER = "packs/p1/pack.json"


class Server:
    """A new server beside the backups of an old one."""

    def __init__(self, directory: Path) -> None:
        self.backups = FakeBackupsAdapter()
        self.log = FakeAuditEventsAdapter()
        self.log.store(ENTRY)
        end = self.log.store(ENTRY)
        self.backups.data = {FILE: b"packets", OTHER: b"{}"}
        copies = {path: self.backups.copy_file(path) for path in (FILE, OTHER)}
        self.backups.data = {}
        for name in (OLD, NEW):
            self.backups.store(
                BackupRecord(
                    backup_id=name,
                    started_at=NOW,
                    finished_at=NOW,
                    audit_anchor=AuditAnchor(seq=end.seq, hash=end.hash),
                    databases=tuple(self.backups.describe_waiting_dumps()),
                    files=tuple(
                        SavedFile(path=path, is_new=True, **copy._asdict())
                        for path, copy in copies.items()
                        if copy is not None
                    ),
                )
            )
        self.entries = FakeCatalogEntriesAdapter()
        self.traces = FakeTracesAdapter()
        self.restore = RestoreFilesUseCase(self.backups).execute
        time = FakeTimeAdapter(NOW)
        self.check = CheckRestoredDataUseCase(
            RestoredStores(
                backups=self.backups,
                events=self.log,
                entries=self.entries,
                traces=self.traces,
                artifacts=FakeArtifactsAdapter(directory),
            ),
            AccessGuard(
                self.log,
                time,
                ReviewerRule(FakeReviewerAdapter(), has_four_eyes=False),
            ),
        ).execute


@pytest.fixture
def server(tmp_path: Path) -> Server:
    return Server(tmp_path)


def test_given_empty_server_when_restored_then_newest_backup_and_no_fault(
    server: Server,
) -> None:
    result = server.restore()
    # The same command continues after an interruption.
    assert server.restore() == result

    assert (result.record.backup_id, result.lost_files) == (NEW, ())
    assert server.backups.data == {FILE: b"packets", OTHER: b"{}"}
    assert server.check(NEW, ADMIN).faults == ()
    event = server.log.events[-1].content
    assert (event["action"], event["object_id"]) == ("restore_data", NEW)
    assert server.restore(OLD).record.backup_id == OLD


def test_given_damaged_copy_when_restored_then_rest_is_there_and_fault(
    server: Server,
) -> None:
    server.backups.copies[FILE] = b"PACKETS"

    assert server.restore().lost_files == (FILE,)
    assert server.check(NEW, ADMIN).faults == (f"{FILE} is missing",)

    # A person found the file elsewhere, but it is another one.
    server.backups.data[FILE] = b"other"
    assert server.check(NEW, ADMIN).faults == (f"{FILE} is damaged",)
    server.backups.data[FILE] = b"packets"
    assert server.check(NEW, ADMIN).faults == ()


@pytest.mark.parametrize(
    ("change", "error", "words"),
    [
        (
            lambda backups: backups.damaged_dumps.add(NEW),
            InputDataError,
            "dump of psim .* is damaged",
        ),
        (
            lambda backups: backups.data.update({"vault/t9/x": b""}),
            InputDataError,
            "such as vault/t9/x",
        ),
        (
            lambda backups: setattr(
                backups, "unreadable", ("20261202T020000Z",)
            ),
            InputDataError,
            "20261202T020000Z is not readable",
        ),
        (
            lambda backups: backups.records.clear(),
            NotFoundError,
            "there is no backup",
        ),
    ],
)
def test_given_bad_backup_or_used_server_when_restored_then_no_change(
    server: Server,
    change: Callable[[FakeBackupsAdapter], object],
    error: type[Exception],
    words: str,
) -> None:
    change(server.backups)
    before = dict(server.backups.data)

    with pytest.raises(error, match=words):
        server.restore()

    assert server.backups.data == before


def test_given_wrong_log_when_checked_then_fault(server: Server) -> None:
    server.restore()
    outside = AuditAnchor(seq=2, hash="0" * 64)
    assert server.check(NEW, ADMIN, outside).faults == (
        "audit log: event 2 is not the event of the anchor",
    )

    del server.log.events[1:]
    (fault,) = server.check(NEW, ADMIN).faults
    assert fault.startswith("audit log: event 2")


def test_given_rows_without_files_when_checked_then_faults(
    server: Server,
) -> None:
    server.restore()
    server.entries.store_trace(TRACE)

    (fault,) = server.check(NEW, ADMIN).faults

    assert fault == f"the files of the trace {TRACE.trace_id} are missing"


def test_given_used_server_or_other_role_when_checked_then_refused(
    server: Server,
) -> None:
    server.restore()
    with pytest.raises(AccessDeniedError):
        server.check(NEW, build_caller(Role.REVIEWER))
    server.check(NEW, ADMIN)
    server.log.store(ENTRY)

    with pytest.raises(ConflictError, match="have used PSIM"):
        server.check(NEW, ADMIN)
