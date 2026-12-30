from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from psim_core.model.errors import NotFoundError


class FakeArtifactsAdapter:
    """Keep files in memory, and directories in a directory of the test."""

    def __init__(self, directory: Path) -> None:
        self.files: dict[PurePosixPath, bytes] = {}
        self._directory = directory
        self._locks: set[PurePosixPath] = set()

    def store(self, path: PurePosixPath, data: bytes) -> None:
        self.files[path] = data

    def store_directory(
        self, path: PurePosixPath
    ) -> AbstractContextManager[Path]:
        return self._write_directory(path)

    @contextmanager
    def _write_directory(self, path: PurePosixPath) -> Iterator[Path]:
        with TemporaryDirectory() as name:
            directory = Path(name)
            yield directory
            if self.exists(path):
                return
            for file in directory.rglob("*"):
                if file.is_file():
                    place = path / file.relative_to(directory).as_posix()
                    self.files[place] = file.read_bytes()

    def retrieve(self, path: PurePosixPath) -> bytes:
        try:
            return self.files[path]
        except KeyError:
            raise NotFoundError(f"no file {path}") from None

    def retrieve_directory(self, path: PurePosixPath) -> Path:
        names = [name for name in self.files if name.is_relative_to(path)]
        if not names:
            raise NotFoundError(f"no directory {path}")
        for name in names:
            target = self._directory / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(self.files[name])
        return self._directory / path

    def exists(self, path: PurePosixPath) -> bool:
        return any(name.is_relative_to(path) for name in self.files)

    @contextmanager
    def lock(self, path: PurePosixPath) -> Iterator[None]:
        # The real lock waits for ever when its owner asks again.
        assert path not in self._locks
        self._locks.add(path)
        try:
            yield
        finally:
            self._locks.remove(path)

    def remove(self, path: PurePosixPath) -> None:
        for name in list(self.files):
            if name.is_relative_to(path):
                del self.files[name]
