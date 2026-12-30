"""Secrets of the pseudonyms in files of one user (ADR-PSIM-054).

The files are not encrypted, and `psim backup` must leave them out. In release
R2 they move into the Key Store.
"""

import secrets
from pathlib import Path, PurePosixPath
from typing import Final

from psim_adapters.filesystem.atomic_store import AtomicStore
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.publication.pseudonyms import SECRET_LENGTH

_DIRECTORY_MODE: Final = 0o700
_FILE_MODE: Final = 0o600


class FilesystemPseudonymSecretsAdapter:
    """Adapter of ForStoringPseudonymSecrets."""

    def __init__(self, root: Path) -> None:
        """Use a directory of its own, such as `/data/keys/pseudonyms`."""
        self._root = root
        self._store = AtomicStore(root)

    def create(self, trace_id: str) -> bytes:
        """Make a secret for a trace, or return the one that it has."""
        self._root.mkdir(parents=True, exist_ok=True)
        # The directory protects the file before the file has its mode.
        self._root.chmod(_DIRECTORY_MODE)
        secret = secrets.token_bytes(SECRET_LENGTH)
        path = _get_path(trace_id)
        if self._store.create_file(path, secret, mode=_FILE_MODE):
            return secret
        return self.retrieve(trace_id)

    def retrieve(self, trace_id: str) -> bytes:
        """Return the secret of a trace."""
        try:
            secret = self._store.resolve(_get_path(trace_id)).read_bytes()
        except FileNotFoundError:
            raise NotFoundError(
                f"{trace_id} has no secret for its pseudonyms"
            ) from None
        if len(secret) != SECRET_LENGTH:
            raise InputDataError(
                f"the secret for the pseudonyms of {trace_id} is damaged"
            )
        return secret

    def remove(self, trace_id: str) -> None:
        """Delete the secret of a trace. A missing one is not an error."""
        self._store.remove(_get_path(trace_id))


def _get_path(trace_id: str) -> PurePosixPath:
    return PurePosixPath(f"{trace_id.removeprefix('sha256:')}.secret")
