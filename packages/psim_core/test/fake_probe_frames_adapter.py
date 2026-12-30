from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path

from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.trace_reports import Transport


class FakeProbeFramesAdapter:
    """Return the frames that the test sets, and count the calls."""

    def __init__(self, frames: Sequence[ProbeFrame]) -> None:
        self.frames = frames
        self.calls: list[Path] = []
        self.key_logs: list[bytes | None] = []
        self.preferences: list[Mapping[str, str]] = []
        self.transports: list[Transport | None] = []
        # Frames that only a reading of the whole trace returns.
        self.tunnelled: frozenset[int] = frozenset()

    def decode(
        self,
        trace: Path,
        rules: ProbeRules,
        more_fields: Sequence[str] = (),  # noqa: ARG002 - the frames have its fields
        key_log: bytes | None = None,
        transport: Transport | None = None,
    ) -> Iterator[ProbeFrame]:
        self.calls.append(trace)
        self.preferences.append(rules.preferences)
        self.key_logs.append(key_log)
        self.transports.append(transport)
        for frame in self.frames:
            if transport is None or (
                frame.transport is transport
                and frame.number not in self.tunnelled
            ):
                yield frame
