from collections.abc import Iterator, Sequence

from psim_core.model.audit import (
    AuditAnchor,
    AuditEntry,
    AuditEvent,
    AuditQuery,
)


class FakeAuditEventsAdapter:
    """Audit log in memory."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def store(self, entry: AuditEntry) -> AuditEvent:
        last = None
        if self.events:
            last = AuditAnchor(
                seq=self.events[-1].seq, hash=self.events[-1].hash
            )
        self.events.append(AuditEvent.seal(entry, last))
        return self.events[-1]

    def retrieve_newest(self, query: AuditQuery) -> Sequence[AuditEvent]:
        wanted = query.model_dump(
            mode="json", exclude={"before", "limit"}, exclude_none=True
        )
        found = [
            event
            for event in reversed(self.events)
            if (query.before is None or event.seq < query.before)
            and wanted.items() <= dict(event.content).items()
        ]
        return found[: query.limit]

    def retrieve_all(self) -> Iterator[AuditEvent]:
        yield from self.events
