from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

from psim_core.decoding.ports.for_writing_derived_traces import (
    DerivedCapture,
    FrameChange,
)

DERIVED_ID = f"sha256:{'d' * 64}"


class FakeDerivedTracesAdapter:
    """Remember the changes, and miss those of the frames in `broken`."""

    def __init__(self, broken: Iterable[int] = ()) -> None:
        self.changes: list[FrameChange] = []
        self._broken = frozenset(broken)

    @contextmanager
    def write(
        self, source: Path, changes: Iterable[FrameChange]
    ) -> Iterator[DerivedCapture]:
        self.changes = list(changes)
        missed = tuple(c for c in self.changes if c.frame in self._broken)
        yield DerivedCapture(
            source.with_name("derived.tmp"), DERIVED_ID, missed
        )
