from psim_core.model.errors import ConflictError, NotFoundError


class FakeKeysAdapter:
    """Keep the values of the keys in memory."""

    def __init__(self) -> None:
        self.values: dict[str, bytes] = {}

    def store(self, key_id: str, value: bytes) -> None:
        if self.values.setdefault(key_id, value) != value:
            raise ConflictError(f"{key_id} has another value")

    def retrieve(self, key_id: str) -> bytes:
        try:
            return self.values[key_id]
        except KeyError:
            raise NotFoundError(f"no key {key_id}") from None

    def exists(self, key_id: str) -> bool:
        return key_id in self.values

    def remove(self, key_id: str) -> None:
        self.values.pop(key_id, None)
