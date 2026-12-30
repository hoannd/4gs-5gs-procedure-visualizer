import errno
from pathlib import Path

import pytest

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_core.model.errors import TemporaryError


def test_given_directory_when_left_then_deleted_with_its_files(
    tmp_path: Path,
) -> None:
    area = TemporaryArea(tmp_path / "area")

    with area.open_directory() as first, area.open_directory() as second:
        (first / "part").write_bytes(b"data")
        assert first != second
        assert first.stat().st_mode & 0o777 == 0o700

    assert list((tmp_path / "area").iterdir()) == []


def test_given_killed_program_when_cleaned_then_only_its_files_go(
    tmp_path: Path,
) -> None:
    area = TemporaryArea(tmp_path)
    abandoned = tmp_path / "abandoned"
    abandoned.mkdir()
    (abandoned / "part").write_bytes(b"data")

    with area.open_directory() as directory:
        # Another worker cleans the same area.
        assert TemporaryArea(tmp_path).remove_abandoned() == 1

        assert list(tmp_path.iterdir()) == [directory]


def test_given_full_disk_when_used_then_the_job_can_run_again(
    tmp_path: Path,
) -> None:
    area = TemporaryArea(tmp_path)

    with pytest.raises(TemporaryError), area.open_directory():
        raise OSError(errno.ENOSPC, "no space")

    assert list(tmp_path.iterdir()) == []
