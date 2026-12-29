from collections.abc import Iterator, Sequence
from pathlib import Path

from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.model.probe_rules import ProbeRules


class FakeProbeFramesAdapter:
    """Return the frames that the test sets, and count the calls."""

    def __init__(self, frames: Sequence[ProbeFrame]) -> None:
        self.frames = frames
        self.calls: list[Path] = []
        self.key_logs: list[bytes | None] = []

    def decode(
        self,
        trace: Path,
        rules: ProbeRules,  # noqa: ARG002 - the frames have its fields
        more_fields: Sequence[str] = (),  # noqa: ARG002 - the same
        key_log: bytes | None = None,
    ) -> Iterator[ProbeFrame]:
        self.calls.append(trace)
        self.key_logs.append(key_log)
        yield from self.frames
