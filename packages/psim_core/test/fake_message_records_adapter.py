from collections.abc import Iterator, Sequence

from psim_core.model import DecodeManifest, MessageRecord


class FakeMessageRecordsAdapter:
    """Return the records that the test sets, and count the calls."""

    def __init__(self, records: Sequence[MessageRecord]) -> None:
        self.records = records
        self.calls: list[str] = []

    def decode(self, manifest: DecodeManifest) -> Iterator[MessageRecord]:
        self.calls.append(manifest.manifest_id)
        yield from self.records
