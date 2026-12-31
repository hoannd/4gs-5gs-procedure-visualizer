"""Test the waiting directory for uploads."""

import errno
import fcntl
import hashlib
from datetime import UTC, datetime
from pathlib import Path

import pytest

from psim_adapters.filesystem import filesystem_uploads_adapter
from psim_adapters.filesystem.filesystem_uploads_adapter import (
    FilesystemUploadsAdapter,
)
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
    TemporaryError,
)
from psim_core.model.uploads import UploadRequest

DATA = b"the packets"
REQUEST = UploadRequest(
    name="lab trace.pcapng",
    size=len(DATA),
    sha256=hashlib.sha256(DATA).hexdigest(),
)


@pytest.fixture
def uploads(tmp_path: Path) -> FilesystemUploadsAdapter:
    return FilesystemUploadsAdapter(tmp_path / "incoming")


def test_given_two_parts_when_appended_then_file_has_name_and_data(
    uploads: FilesystemUploadsAdapter,
) -> None:
    upload_id = uploads.create(REQUEST).upload_id

    first = uploads.append(upload_id, 0, DATA[:4])
    between = uploads.retrieve(upload_id)
    last = uploads.append(upload_id, 4, DATA[4:])

    assert (first.received, first.complete) == (4, False)
    assert between == first
    assert (last.received, last.complete) == (len(DATA), True)
    assert uploads.retrieve(upload_id) == last
    file = uploads.retrieve_file(upload_id)
    assert (file.name, file.read_bytes()) == (REQUEST.name, DATA)


def test_given_part_at_wrong_place_when_appended_then_data_stays(
    uploads: FilesystemUploadsAdapter,
) -> None:
    upload_id = uploads.create(REQUEST).upload_id
    uploads.append(upload_id, 0, DATA[:4])

    with pytest.raises(ConflictError, match="has 4 bytes, not 0"):
        uploads.append(upload_id, 0, DATA[:4])
    with pytest.raises(InputDataError, match="more than"):
        uploads.append(upload_id, 4, DATA)

    assert uploads.retrieve(upload_id).received == 4


def test_given_other_hash_when_all_sent_then_upload_starts_again(
    uploads: FilesystemUploadsAdapter,
) -> None:
    upload_id = uploads.create(REQUEST).upload_id

    with pytest.raises(InputDataError, match="SHA-256"):
        uploads.append(upload_id, 0, DATA[::-1])

    assert uploads.retrieve(upload_id).received == 0
    assert uploads.append(upload_id, 0, DATA).complete


def test_given_crash_before_completion_when_empty_part_sent_then_complete(
    uploads: FilesystemUploadsAdapter, tmp_path: Path
) -> None:
    upload_id = uploads.create(REQUEST).upload_id
    (tmp_path / "incoming" / upload_id / "part").write_bytes(DATA)

    before = uploads.retrieve(upload_id)

    assert (before.received, before.complete) == (len(DATA), False)
    assert uploads.append(upload_id, len(DATA), b"").complete


def test_given_incomplete_or_complete_upload_when_misused_then_conflict(
    uploads: FilesystemUploadsAdapter,
) -> None:
    upload_id = uploads.create(REQUEST).upload_id

    with pytest.raises(ConflictError, match="not complete"):
        uploads.retrieve_file(upload_id)
    uploads.append(upload_id, 0, DATA)
    with pytest.raises(ConflictError, match="is complete"):
        uploads.append(upload_id, len(DATA), b"")


def test_given_other_part_at_work_when_appended_then_conflict(
    uploads: FilesystemUploadsAdapter, tmp_path: Path
) -> None:
    upload_id = uploads.create(REQUEST).upload_id
    with (tmp_path / "incoming" / upload_id / "part").open("rb") as file:
        fcntl.flock(file, fcntl.LOCK_EX)

        with pytest.raises(ConflictError, match="another part"):
            uploads.append(upload_id, 0, DATA)


@pytest.mark.parametrize(
    "upload_id", ["../../etc", f"up-{'0' * 32}", "", f"up-{'0' * 32}\n"]
)
def test_given_unknown_upload_when_used_then_not_found(
    uploads: FilesystemUploadsAdapter, upload_id: str
) -> None:
    with pytest.raises(NotFoundError):
        uploads.retrieve(upload_id)
    with pytest.raises(NotFoundError):
        uploads.append(upload_id, 0, DATA)


def test_given_upload_when_removed_then_directory_is_empty(
    uploads: FilesystemUploadsAdapter, tmp_path: Path
) -> None:
    upload_id = uploads.create(REQUEST).upload_id

    uploads.remove(upload_id)
    uploads.remove(upload_id)

    assert not list((tmp_path / "incoming").iterdir())


def test_given_full_disk_when_appended_then_temporary_and_data_stays(
    uploads: FilesystemUploadsAdapter, monkeypatch: pytest.MonkeyPatch
) -> None:
    upload_id = uploads.create(REQUEST).upload_id
    uploads.append(upload_id, 0, DATA[:4])

    def fail(*_: object) -> None:
        raise OSError(errno.ENOSPC, "no space")

    monkeypatch.setattr(filesystem_uploads_adapter, "_complete", fail)
    with pytest.raises(TemporaryError, match="disk is full"):
        uploads.append(upload_id, 4, DATA[4:])

    assert not uploads.retrieve(upload_id).complete


def test_given_directory_when_missing_then_not_writable(
    uploads: FilesystemUploadsAdapter,
) -> None:
    assert not uploads.is_writable()
    uploads.create(REQUEST)
    assert uploads.is_writable()


def test_given_disk_when_measured_then_free_space_fits_in_the_disk(
    tmp_path: Path,
) -> None:
    space = FilesystemUploadsAdapter(tmp_path).measure_space()

    assert 0 <= space.free <= space.total
    assert space.total > 0


def test_given_no_directory_when_idle_asked_then_nothing(
    uploads: FilesystemUploadsAdapter,
) -> None:
    assert uploads.retrieve_idle(datetime.now(UTC)) == []
