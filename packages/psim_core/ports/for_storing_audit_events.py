"""Port to the audit log."""

from collections.abc import Iterator, Sequence
from typing import Protocol

from psim_core.model.audit import AuditEntry, AuditEvent, AuditQuery


class ForStoringAuditEvents(Protocol):
    """Keep what people did. The log only grows (SAD G.1.4)."""

    def store(self, entry: AuditEntry) -> AuditEvent:
        """Add one event at the end of the chain.

        Raises:
            TemporaryError: The log cannot take the event now.
        """
        ...

    def retrieve_newest(self, query: AuditQuery) -> Sequence[AuditEvent]:
        """Return the events that the query allows, the newest one first."""
        ...

    def retrieve_all(self) -> Iterator[AuditEvent]:
        """Give all events in the order of their numbers, one at a time."""
        ...
