"""Write files and directories in one operation (SAD B.4.5).

New data goes into a staging directory on the same disk. A rename then moves
it to its place, so a reader sees all of it or nothing. A file that goes takes
the opposite way.
"""

import errno
import fcntl
import hashlib
import os
import shutil
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from typing import Final

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_core.model.errors import ConflictError, InputDataError

_STAGING: Final = ".staging"
_LOCKS: Final = ".locks"
_COPY_BYTES: Final = 1 << 20
_PLACE_TAKEN: Final = frozenset({errno.ENOTEMPTY, errno.EEXIST})


class AtomicStore:
    """A tree of files below one root directory."""

    def __init__(self, root: Path) -> None:
        """Use a root directory. The first write creates it."""
        self._root = root
        self._staging = TemporaryArea(root / _STAGING)

    def resolve(self, path: PurePosixPath) -> Path:
        """Return the place of a path on the disk.

        Raises:
            InputDataError: The path is empty, leaves the root or has a
                hidden name.
        """
        if (
            not path.parts
            or path.is_absolute()
            or any(part.startswith(".") for part in path.parts)
        ):
            raise InputDataError(f"{str(path)!r} is not a path in the store")
        return self._root.joinpath(*path.parts)

    def write_file(
        self, path: PurePosixPath, data: bytes, *, mode: int | None = None
    ) -> None:
        """Write a file, and replace an old one.

        Args:
            path: Place in the store.
            data: Content of the file.
            mode: Permissions of the file, if not those of the process.
        """

        def write(staged: Path) -> None:
            if mode is not None:
                staged.touch(mode)
            staged.write_bytes(data)

        self._put(path, write)

    def create_file(
        self, path: PurePosixPath, data: bytes, *, mode: int
    ) -> bool:
        """Write a file, but never replace one.

        Returns:
            False when the file is already there, also when another process
            was faster.
        """
        target = self.resolve(path)
        with self._staging.open_directory() as staging:
            staged = staging / "file"
            staged.touch(mode)
            staged.write_bytes(data)
            _sync(staged)
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                target.hardlink_to(staged)
            except FileExistsError:
                return False
            _sync(target.parent)
        return True

    def copy_file(self, path: PurePosixPath, source: Path) -> None:
        """Copy a file, and replace an old one.

        A file of this store gets a second name and no second copy. That is
        safe, because the store replaces files and never changes their data.
        """
        self._put(path, lambda staged: self._link_or_copy(source, staged))

    def copy_with_hash(
        self,
        path: PurePosixPath,
        source: Path,
        expected: str | None = None,
    ) -> str:
        """Copy a file, and return the SHA-256 of the data in the copy.

        Raises:
            ConflictError: The data do not have the expected hash. The place
                stays as it is.
        """
        digest = hashlib.sha256()

        def write(staged: Path) -> None:
            with source.open("rb") as reader, staged.open("wb") as writer:
                while part := reader.read(_COPY_BYTES):
                    digest.update(part)
                    writer.write(part)
            if expected not in {None, digest.hexdigest()}:
                raise ConflictError(f"{path} does not have the expected hash")

        self._put(path, write)
        return digest.hexdigest()

    def _link_or_copy(self, source: Path, staged: Path) -> None:
        if source.is_relative_to(self._root):
            try:
                staged.hardlink_to(source)
            except OSError:
                # Some file systems have no hard links.
                pass
            else:
                return
        shutil.copyfile(source, staged)

    def _put(
        self, path: PurePosixPath, write: Callable[[Path], object]
    ) -> None:
        target = self.resolve(path)
        with self._staging.open_directory() as staging:
            staged = staging / "file"
            write(staged)
            _sync(staged)
            target.parent.mkdir(parents=True, exist_ok=True)
            staged.replace(target)
            _sync(target.parent)

    @contextmanager
    def write_directory(self, path: PurePosixPath) -> Iterator[Path]:
        """Give an empty directory and move it to its place at the end.

        A directory that is already in this place stays.
        """
        target = self.resolve(path)
        with self._staging.open_directory() as staging:
            staged = staging / "directory"
            staged.mkdir()
            yield staged
            for item in (*staged.rglob("*"), staged):
                _sync(item)
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                staged.rename(target)
            except OSError as err:
                if err.errno not in _PLACE_TAKEN:
                    raise
            _sync(target.parent)

    def remove(self, path: PurePosixPath) -> None:
        """Delete a file or a directory. A missing one is not an error.

        It also deletes what a program left behind when it was killed: the
        rest of an older deletion, or of a write that did not end.
        """
        target = self.resolve(path)
        with self._staging.open_directory() as staging:
            removed = staging / "removed"
            try:
                target.rename(removed)
            except FileNotFoundError, NotADirectoryError:
                pass
            else:
                _sync(target.parent)
                # Here a failure is an error. The area itself ignores it.
                if removed.is_dir():
                    shutil.rmtree(removed)
                else:
                    removed.unlink()
        self.remove_abandoned()

    def remove_abandoned(self) -> None:
        """Delete the parts of files that a killed program left behind."""
        self._staging.remove_abandoned()

    @contextmanager
    def lock(self, path: PurePosixPath) -> Iterator[None]:
        """Let one writer at a time work on a path. Readers do not wait.

        The path does not need to exist. The system ends the lock of a
        program that dies.
        """
        self.resolve(path)
        place = self._root / _LOCKS / "-".join(path.parts)
        place.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(place, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX)
            yield
        finally:
            os.close(descriptor)


def _sync(path: Path) -> None:
    # Without this, a power failure can leave an empty file after the rename.
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
