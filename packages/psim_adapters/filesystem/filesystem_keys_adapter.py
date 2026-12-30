"""Keys of the lab in files that only one user can read (ADR-PSIM-035).

The files are not encrypted. The Key Store of release R2 does that, and until
then the use case takes keys of lab traces only.
"""

from pathlib import Path, PurePosixPath
from typing import Final

from psim_adapters.filesystem.atomic_store import AtomicStore
from psim_core.model.errors import ConflictError, NotFoundError

_DIRECTORY_MODE: Final = 0o700
_FILE_MODE: Final = 0o600


class FilesystemKeysAdapter:
    """Adapter of ForStoringKeys."""

    def __init__(self, root: Path) -> None:
        """Use the directory of the keys, such as `/data/keys`."""
        self._root = root
        self._store = AtomicStore(root)

    def store(self, key_id: str, value: bytes) -> None:
        """Store the value of a key."""
        if self.exists(key_id):
            if self.retrieve(key_id) != value:
                raise ConflictError(f"{key_id} has another value")
            return
        self._root.mkdir(parents=True, exist_ok=True)
        # The directory protects the file before the file has its mode.
        self._root.chmod(_DIRECTORY_MODE)
        self._store.write_file(_get_path(key_id), value, mode=_FILE_MODE)

    def retrieve(self, key_id: str) -> bytes:
        """Return the value of a key."""
        try:
            return self._store.resolve(_get_path(key_id)).read_bytes()
        except FileNotFoundError:
            raise NotFoundError(f"the key store has no key {key_id}") from None

    def exists(self, key_id: str) -> bool:
        """Tell whether the store has the key."""
        return self._store.resolve(_get_path(key_id)).is_file()

    def remove(self, key_id: str) -> None:
        """Delete a key. A missing key is not an error."""
        self._store.remove(_get_path(key_id))


def _get_path(key_id: str) -> PurePosixPath:
    return PurePosixPath(f"{key_id}.key")
