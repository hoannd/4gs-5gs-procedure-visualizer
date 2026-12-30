"""Large temporary files on the data disk (ADR-PSIM-039).

In production `/tmp` is in the memory of the worker, and it is small. So the
copies of a trace go here. A key never does: see `programs.py`.
"""

import errno
import fcntl
import os
import shutil
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import mkdtemp
from typing import Final

from psim_core.model.errors import TemporaryError

_DISK_FULL: Final = frozenset({errno.ENOSPC, errno.EDQUOT})


class TemporaryArea:
    """A directory for the temporary directories of all PSIM programs.

    A program that is killed cannot delete its files. So each directory has
    a lock, which the kernel opens when its program ends in any way.
    """

    def __init__(self, root: Path) -> None:
        """Use a root directory. The first use creates it."""
        self._root = root

    @contextmanager
    def open_directory(self) -> Iterator[Path]:
        """Give an empty directory, and delete it at the end.

        Raises:
            TemporaryError: The disk is full.
        """
        try:
            with self._lock_root():
                # Only the user of this process can read it.
                directory = Path(mkdtemp(dir=self._root))
                lock = _lock(directory)
            try:
                yield directory
            finally:
                shutil.rmtree(directory, ignore_errors=True)
                os.close(lock)
        except OSError as err:
            if err.errno in _DISK_FULL:
                raise TemporaryError("the disk is full") from err
            raise

    def remove_abandoned(self) -> int:
        """Delete the directories whose program has ended.

        Returns:
            The number of deleted directories.
        """
        count = 0
        with self._lock_root():
            for directory in self._root.iterdir():
                try:
                    lock = _lock(directory, wait=False)
                except BlockingIOError, FileNotFoundError:
                    # At work, or its program deletes it at this moment.
                    continue
                shutil.rmtree(directory, ignore_errors=True)
                os.close(lock)
                count += 1
        return count

    @contextmanager
    def _lock_root(self) -> Iterator[None]:
        # Without it, a new directory has no lock for a short time.
        self._root.mkdir(mode=0o700, parents=True, exist_ok=True)
        lock = _lock(self._root)
        try:
            yield
        finally:
            os.close(lock)


def _lock(directory: Path, *, wait: bool = True) -> int:
    descriptor = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
    except BaseException:
        os.close(descriptor)
        raise
    return descriptor
