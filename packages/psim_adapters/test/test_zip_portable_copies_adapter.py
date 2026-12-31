from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import pytest

from psim_adapters.filesystem.zip_portable_copies_adapter import (
    ZipPortableCopiesAdapter,
)
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    TemporaryError,
)

CONFIG = PurePosixPath("config.json")


@pytest.fixture
def app(tmp_path: Path) -> Path:
    site = tmp_path / "app" / "site"
    site.mkdir(parents=True)
    (site.parent / "start.py").write_text("start")
    (site / "index.html").write_text('<script src="./assets/a.js">')
    (site / "config.json").write_text("old")
    return site.parent


def test_given_files_when_written_then_they_replace_those_of_the_app(
    tmp_path: Path, app: Path
) -> None:
    target = tmp_path / "new" / "copy.zip"
    other = tmp_path / "other.zip"

    for place in (target, other):
        ZipPortableCopiesAdapter(app, place).write([(CONFIG, b"new")])

    with ZipFile(target) as archive:
        assert sorted(archive.namelist()) == [
            "psim-portable/site/config.json",
            "psim-portable/site/index.html",
            "psim-portable/start.py",
        ]
        assert archive.read("psim-portable/site/config.json") == b"new"
    assert list(target.parent.iterdir()) == [target]
    assert target.read_bytes() == other.read_bytes()


def test_given_error_in_files_when_written_then_no_copy(
    tmp_path: Path, app: Path
) -> None:
    def fail() -> Iterator[tuple[PurePosixPath, bytes]]:
        yield CONFIG, b"new"
        raise InputDataError("raw")

    target = tmp_path / "new" / "copy.zip"

    with pytest.raises(InputDataError, match="raw"):
        ZipPortableCopiesAdapter(app, target).write(fail())

    assert list(target.parent.iterdir()) == []


def test_given_existing_file_when_written_then_kept(
    tmp_path: Path, app: Path
) -> None:
    target = tmp_path / "copy.zip"
    target.write_text("mine")

    with pytest.raises(ConflictError, match="another name"):
        ZipPortableCopiesAdapter(app, target).write([])

    assert target.read_text() == "mine"


def test_given_file_as_directory_when_written_then_problem_named(
    app: Path,
) -> None:
    target = app / "start.py" / "copy.zip"

    with pytest.raises(TemporaryError, match="cannot write"):
        ZipPortableCopiesAdapter(app, target).write([])


@pytest.mark.parametrize(
    ("page", "problem"),
    [(None, "no file"), ('<script src="/assets/a.js">', "build:portable")],
)
def test_given_wrong_app_when_written_then_refused(
    tmp_path: Path, app: Path, page: str | None, problem: str
) -> None:
    index = app / "site" / "index.html"
    if page is None:
        index.unlink()
    else:
        index.write_text(page)

    with pytest.raises(InputDataError, match=problem):
        ZipPortableCopiesAdapter(app, tmp_path / "copy.zip").write([])
