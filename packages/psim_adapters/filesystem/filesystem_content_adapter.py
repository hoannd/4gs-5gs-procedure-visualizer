"""Built content in the publish root on a local disk (B.7.4)."""

from pathlib import Path, PurePosixPath

from psim_adapters.filesystem.atomic_store import AtomicStore
from psim_core.model.errors import NotFoundError


class FilesystemContentAdapter:
    """Adapter of ForRetrievingContent."""

    def __init__(self, root: Path) -> None:
        """Use the data directory, such as `/data`."""
        self._store = AtomicStore(root / "publish")

    def retrieve(self, content_rev: str, path: PurePosixPath) -> bytes:
        """Return one file. The path starts with `scenario` or `spec`."""
        kind, *rest = path.parts
        place = PurePosixPath(kind, content_rev, *rest)
        try:
            return self._store.resolve(place).read_bytes()
        except FileNotFoundError, NotADirectoryError, IsADirectoryError:
            raise NotFoundError(f"no built file {place}") from None

    def exists(self, content_rev: str) -> bool:
        """Tell whether the scenarios of this revision are built."""
        place = PurePosixPath("scenario", content_rev)
        return self._store.resolve(place).is_dir()
