"""Evidence Store and publish root on a local disk."""

from contextlib import AbstractContextManager
from pathlib import Path, PurePosixPath

from psim_adapters.filesystem.atomic_store import AtomicStore
from psim_core.model.errors import NotFoundError


class FilesystemArtifactsAdapter:
    """Adapter of ForStoringArtifacts."""

    def __init__(self, root: Path) -> None:
        """Use the data directory, such as `/data`."""
        self._store = AtomicStore(root)

    def store(self, path: PurePosixPath, data: bytes) -> None:
        """Write one file, and replace an old one in one operation."""
        self._store.write_file(path, data)

    def store_directory(
        self, path: PurePosixPath
    ) -> AbstractContextManager[Path]:
        """Give an empty directory, and move it to its place at the end."""
        return self._store.write_directory(path)

    def retrieve(self, path: PurePosixPath) -> bytes:
        """Return the content of one file."""
        try:
            return self._store.resolve(path).read_bytes()
        except FileNotFoundError, NotADirectoryError:
            raise NotFoundError(f"the store has no file {path}") from None

    def retrieve_directory(self, path: PurePosixPath) -> Path:
        """Return a directory. The caller only reads it."""
        directory = self._store.resolve(path)
        if not directory.is_dir():
            raise NotFoundError(f"the store has no directory {path}")
        return directory

    def exists(self, path: PurePosixPath) -> bool:
        """Tell whether the store has the file or the directory."""
        return self._store.resolve(path).exists()

    def lock(self, path: PurePosixPath) -> AbstractContextManager[None]:
        """Hold a part of the store for one writer. Another writer waits."""
        return self._store.lock(path)

    def remove(self, path: PurePosixPath) -> None:
        """Delete a file or a directory."""
        self._store.remove(path)
