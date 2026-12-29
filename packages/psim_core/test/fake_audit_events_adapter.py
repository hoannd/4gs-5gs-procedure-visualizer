from collections.abc import Iterator

from psim_core.model.audit import AuditAnchor, AuditEntry, AuditEvent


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

    def retrieve_all(self) -> Iterator[AuditEvent]:
        yield from self.events
