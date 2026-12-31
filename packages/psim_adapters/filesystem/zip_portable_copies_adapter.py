"""Portable copy of the published files as a ZIP file."""

from collections.abc import Iterable, Iterator
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Final
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    TemporaryError,
)

_ROOT: Final = PurePosixPath("psim-portable")
_SITE: Final = PurePosixPath("site")
_FIRST_PAGE: Final = _SITE / "index.html"
# The build for the root of a server has such addresses. They do not work in
# a directory (SAD-PSIM-001, E.1.2).
_ROOT_ADDRESS: Final = b'src="/'
# The same inputs give the same bytes, so the file has no real time.
_TIME: Final = (1980, 1, 1, 0, 0, 0)
_REGULAR_FILE: Final = 0o100644


class ZipPortableCopiesAdapter:
    """Adapter of ForWritingPortableCopies."""

    def __init__(self, app: Path, target: Path) -> None:
        """Use the application of `npm run build:portable`.

        Args:
            app: Directory with the program that starts the copy, and with
                the web application in `site/`.
            target: The new ZIP file.
        """
        self._app = app
        self._target = target

    def write(self, files: Iterable[tuple[PurePosixPath, bytes]]) -> None:
        """Add these files to the application, and close the copy."""
        self._check_app()
        if self._target.exists():
            raise ConflictError(f"{self._target} exists, give another name")
        parent = self._target.parent
        try:
            parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=parent, prefix=".psim-") as staging:
                staged = Path(staging, "copy.zip")
                self._write_archive(staged, files)
                staged.rename(self._target)
        except OSError as err:
            raise TemporaryError(
                f"cannot write {self._target}: {err.strerror}"
            ) from err

    def _check_app(self) -> None:
        page = self._app / _FIRST_PAGE
        if not page.is_file():
            raise InputDataError(f"{self._app} has no file {_FIRST_PAGE}")
        if _ROOT_ADDRESS in page.read_bytes():
            raise InputDataError(
                f"the application in {self._app} works only at the root of a "
                "server; build it with `npm run build:portable`"
            )

    def _write_archive(
        self, staged: Path, files: Iterable[tuple[PurePosixPath, bytes]]
    ) -> None:
        with ZipFile(staged, "w", ZIP_DEFLATED) as archive:
            written = set()
            for path, data in files:
                written.add(_SITE / path)
                _add_file(archive, _SITE / path, data)
            for path, data in self._list_app_files():
                if path not in written:
                    _add_file(archive, path, data)

    def _list_app_files(self) -> Iterator[tuple[PurePosixPath, bytes]]:
        for place in sorted(self._app.rglob("*")):
            if place.is_file():
                yield (
                    PurePosixPath(place.relative_to(self._app).as_posix()),
                    place.read_bytes(),
                )


def _add_file(archive: ZipFile, path: PurePosixPath, data: bytes) -> None:
    entry = ZipInfo(str(_ROOT / path), _TIME)
    entry.compress_type = ZIP_DEFLATED
    entry.external_attr = _REGULAR_FILE << 16
    archive.writestr(entry, data)
