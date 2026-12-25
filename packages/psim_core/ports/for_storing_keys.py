"""Port to the Key Store."""

from typing import Protocol


class ForStoringKeys(Protocol):
    """Keep the values of the keys, encrypted and apart from other data."""

    def store(self, key_id: str, value: bytes) -> None:
        """Encrypt and store the value of a key.

        Raises:
            ConflictError: The store has another value for this key.
        """
        ...

    def retrieve(self, key_id: str) -> bytes:
        """Return the value of a key. Only the stage Decipher needs it.

        Raises:
            NotFoundError: The store does not have this key.
        """
        ...

    def exists(self, key_id: str) -> bool:
        """Tell whether the store has the key."""
        ...

    def remove(self, key_id: str) -> None:
        """Delete a key. A missing key is not an error."""
        ...
