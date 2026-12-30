import hashlib

from psim_core.model.errors import NotFoundError


class FakePseudonymSecretsAdapter:
    """Keep the secrets in memory. Each new secret is another one."""

    def __init__(self) -> None:
        self.values: dict[str, bytes] = {}
        self._count = 0

    def create(self, trace_id: str) -> bytes:
        if trace_id not in self.values:
            self._count += 1
            text = f"{trace_id} {self._count}"
            self.values[trace_id] = hashlib.sha256(text.encode()).digest()
        return self.values[trace_id]

    def retrieve(self, trace_id: str) -> bytes:
        try:
            return self.values[trace_id]
        except KeyError:
            raise NotFoundError(f"no secret of {trace_id}") from None

    def remove(self, trace_id: str) -> None:
        self.values.pop(trace_id, None)
