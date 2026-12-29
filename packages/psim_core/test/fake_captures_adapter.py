from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path

from psim_core.intake.ports.for_merging_captures import (
    MergedCapture,
    PacketMark,
)
from psim_core.model.identifiers import CapturedFrame


class FakeCapturesAdapter:
    """Merge frames that the test sets for the name of each file.

    Each file has one interface. The merged file has the names of the inputs.
    """

    def __init__(
        self, directory: Path, frames: Mapping[str, Sequence[CapturedFrame]]
    ) -> None:
        self.frames = frames
        self.drop_filters: list[str] = []
        self._directory = directory
        self._merged: list[CapturedFrame] = []

    def count_packets(self, file: Path) -> int:
        # One packet of each file is from a user, and the merge drops it.
        return len(self.frames[file.name]) + 1

    def read_marks(
        self, file: Path, message_fields: Sequence[str]
    ) -> Iterator[PacketMark]:
        assert message_fields
        for frame in self.frames[file.name]:
            yield PacketMark(frame.ts_ns, frame.data)

    @contextmanager
    def merge(
        self,
        files: Sequence[Path],
        clock_offsets_ns: Sequence[int],
        drop_filter: str,
    ) -> Iterator[MergedCapture]:
        self.drop_filters.append(drop_filter)
        self._merged = sorted(
            (
                frame._replace(
                    interface_id=number, ts_ns=frame.ts_ns - offset_ns
                )
                for number, (file, offset_ns) in enumerate(
                    zip(files, clock_offsets_ns, strict=True)
                )
                for frame in self.frames[file.name]
            ),
            key=lambda frame: frame.ts_ns,
        )
        merged = self._directory / "merged.tmp"
        merged.write_text(" ".join(file.name for file in files))
        yield MergedCapture(merged, (1,) * len(files))
        merged.unlink()

    def read_frames(self, merged: Path) -> Iterator[CapturedFrame]:
        assert merged.exists()
        yield from self._merged
