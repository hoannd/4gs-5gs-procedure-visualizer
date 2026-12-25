from collections.abc import Sequence
from pathlib import Path

from psim_core.model.errors import NotFoundError


class FakeTracesAdapter:
    """Remember the paths of the files, and copy nothing."""

    def __init__(self) -> None:
        self._merged: dict[str, Path] = {}
        self._derived: dict[tuple[str, str], Path] = {}

    def store(
        self,
        trace_id: str,
        merged: Path,
        originals: Sequence[Path],  # noqa: ARG002 - no port method returns it
    ) -> None:
        self._merged.setdefault(trace_id, merged)

    def store_derived(
        self, trace_id: str, manifest_id: str, derived: Path
    ) -> None:
        self.retrieve(trace_id)
        self._derived.setdefault((trace_id, manifest_id), derived)

    def retrieve(self, trace_id: str) -> Path:
        try:
            return self._merged[trace_id]
        except KeyError:
            raise NotFoundError(f"no trace {trace_id}") from None

    def retrieve_derived(self, trace_id: str, manifest_id: str) -> Path:
        try:
            return self._derived[trace_id, manifest_id]
        except KeyError:
            raise NotFoundError(f"no derived trace {manifest_id}") from None

    def exists(self, trace_id: str) -> bool:
        return trace_id in self._merged

    def remove(self, trace_id: str) -> None:
        self._merged.pop(trace_id, None)
        for key in [key for key in self._derived if key[0] == trace_id]:
            del self._derived[key]
