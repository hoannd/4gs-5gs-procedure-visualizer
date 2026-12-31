"""Backups on a real disk."""

import errno
from datetime import UTC, datetime
from pathlib import Path

import pytest

from psim_adapters.filesystem.filesystem_backups_adapter import (
    FilesystemBackupsAdapter,
)
from psim_core.model.audit import AuditAnchor
from psim_core.model.backup import BackupRecord, SavedFile
from psim_core.model.errors import InputDataError, TemporaryError

NOW = datetime(2026, 12, 1, 2, tzinfo=UTC)
ANCHOR = AuditAnchor(seq=3, hash="ab" * 32)


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    files = (
        "vault/t1/merged.pcapng",
        "vault/t1/original/core.pcapng",
        "vault/incoming/u1/data",
        "vault/.staging/x/file",
        "packs/p1/pack.json",
        "packs/.locks/p1",
        "keys/tls/k1",
        "keys/pseudonyms/t1",
        "evidence/t1/index/part.parquet",
        "publish/current.json",
    )
    for name in files:
        path = tmp_path / "data" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name, encoding="ascii")
    return tmp_path / "data"


@pytest.fixture
def target(tmp_path: Path) -> Path:
    target = tmp_path / "target"
    waiting = target / "waiting"
    waiting.mkdir(parents=True)
    (waiting / "psim.dump").write_bytes(b"psim")
    (waiting / "keycloak.dump").write_bytes(b"keycloak")
    (waiting / "audit-anchor").write_text(
        f"{ANCHOR.seq}:{ANCHOR.hash}\n", encoding="ascii"
    )
    return target


@pytest.fixture
def backups(data_dir: Path, target: Path) -> FilesystemBackupsAdapter:
    return FilesystemBackupsAdapter(data_dir, target)


def _store(backups: FilesystemBackupsAdapter, name: str) -> BackupRecord:
    record = BackupRecord(
        backup_id=name,
        started_at=NOW,
        finished_at=NOW,
        audit_anchor=backups.retrieve_waiting_anchor(),
        databases=tuple(backups.describe_waiting_dumps()),
        files=(),
    )
    backups.store(record)
    return record


def test_given_data_directory_when_listed_then_only_traces_and_packs(
    backups: FilesystemBackupsAdapter,
) -> None:
    assert set(backups.list_data_files()) == {
        "vault/t1/merged.pcapng",
        "vault/t1/original/core.pcapng",
        "packs/p1/pack.json",
    }


def test_given_dumps_when_stored_then_backup_has_them_and_none_waits(
    backups: FilesystemBackupsAdapter, target: Path
) -> None:
    with backups.open():
        record = _store(backups, "20261201T020000Z")

        assert record.audit_anchor == ANCHOR
        assert [item.name for item in record.databases] == ["keycloak", "psim"]
        assert backups.retrieve_history().records == (record,)
        directory = target / "backups" / record.backup_id
        assert (directory / "psim.dump").read_bytes() == b"psim"
        # The next backup must not close around the same dumps.
        with pytest.raises(InputDataError, match="no complete dump"):
            backups.retrieve_waiting_anchor()

        backups.remove_backup(record.backup_id)
        assert backups.retrieve_history().records == ()
    assert (target / "backups").stat().st_mode & 0o077 == 0
    assert (target / "files").stat().st_mode & 0o077 == 0


def test_given_file_when_copied_and_removed_then_no_empty_directory(
    backups: FilesystemBackupsAdapter, target: Path, data_dir: Path
) -> None:
    name = "vault/t1/original/core.pcapng"
    with backups.open():
        copy = backups.copy_file(name)
        assert copy is not None
        assert backups.list_copies() == {name: copy.size}
        assert (target / "files" / name).read_bytes() == name.encode()

        backups.copy_file("packs/p1/pack.json")
        backups.remove_copy(name)
        assert [p.name for p in (target / "files").iterdir()] == ["packs"]

        (data_dir / "packs/p1/pack.json").unlink()
        assert backups.copy_file("packs/p1/pack.json") is None


def test_given_damaged_record_when_read_then_named(
    backups: FilesystemBackupsAdapter, target: Path
) -> None:
    with backups.open():
        record = _store(backups, "20261201T020000Z")
        (target / "backups" / "b1").mkdir()
        (target / "backups" / "b2").mkdir()
        (target / "backups" / "b2" / "record.json").write_text("{")

        history = backups.retrieve_history()

    assert history.records == (record,)
    assert history.unreadable == ("b1", "b2")


@pytest.mark.parametrize("text", ["3", "x:y", f"0:{'0' * 64}"])
def test_given_wrong_anchor_when_read_then_refused(
    backups: FilesystemBackupsAdapter, target: Path, text: str
) -> None:
    (target / "waiting" / "audit-anchor").write_text(text)

    with pytest.raises(InputDataError, match="is not <seq>:<hash>"):
        backups.retrieve_waiting_anchor()


def test_given_empty_log_when_anchor_read_then_none(
    backups: FilesystemBackupsAdapter, target: Path
) -> None:
    (target / "waiting" / "audit-anchor").write_text("\n")

    assert backups.retrieve_waiting_anchor() is None


def test_given_missing_part_when_used_then_refused(
    backups: FilesystemBackupsAdapter, target: Path, data_dir: Path
) -> None:
    (target / "waiting" / "psim.dump").unlink()
    with pytest.raises(InputDataError, match="no complete dump"):
        backups.describe_waiting_dumps()

    # The disk of the backups is not mounted.
    absent = FilesystemBackupsAdapter(data_dir, target / "none")
    with pytest.raises(InputDataError, match="is not a directory"):
        absent.open().__enter__()

    wrong = FilesystemBackupsAdapter(target, target)
    with pytest.raises(InputDataError, match="has no vault/"):
        wrong.list_data_files()


def test_given_disk_error_when_open_then_temporary_error(
    backups: FilesystemBackupsAdapter,
) -> None:
    with (
        pytest.raises(TemporaryError, match="Input/output error: /backup/x"),
        backups.open(),
    ):
        raise OSError(errno.EIO, "Input/output error", "/backup/x")


def test_given_copies_when_restored_then_only_good_ones(
    backups: FilesystemBackupsAdapter, target: Path, tmp_path: Path
) -> None:
    name, other = "vault/t1/merged.pcapng", "packs/p1/pack.json"
    with backups.open():
        record = _store(backups, "20261201T020000Z")
        saved = []
        for path in (name, other):
            copy = backups.copy_file(path)
            assert copy is not None
            saved.append(SavedFile(path=path, is_new=True, **copy._asdict()))
    good, damaged = saved
    (target / "files" / other).write_text("half")

    new = FilesystemBackupsAdapter(tmp_path / "new", target)

    assert new.restore_file(good)
    assert new.compute_data_hash(name) == good.sha256
    # One that is there already does not need its copy.
    (target / "files" / name).unlink()
    assert new.restore_file(good)
    assert not new.restore_file(damaged)
    assert not (tmp_path / "new" / other).exists()
    assert not new.restore_file(damaged.model_copy(update={"path": "packs/x"}))
    (dump, _) = record.databases
    assert new.compute_dump_hash(record.backup_id, dump.name) == dump.sha256
    assert new.compute_dump_hash(record.backup_id, "none") is None
    assert new.retrieve_publication() is None


def test_given_place_without_backups_when_read_then_refused(
    data_dir: Path, tmp_path: Path
) -> None:
    with pytest.raises(InputDataError, match="has no backups/"):
        FilesystemBackupsAdapter(data_dir, tmp_path).retrieve_history()
