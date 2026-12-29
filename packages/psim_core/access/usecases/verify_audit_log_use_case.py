"""Check that nobody changed the audit log."""

from psim_core.access.audit_chain import ChainReport, check_chain
from psim_core.model.audit import AuditAnchor
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents


class VerifyAuditLogUseCase:
    """Read the whole log and follow its chain of hashes."""

    def __init__(self, events: ForStoringAuditEvents) -> None:
        """Take the audit log."""
        self._events = events

    def execute(self, anchor: AuditAnchor | None = None) -> ChainReport:
        """Return the end of the log and each place that is wrong."""
        return check_chain(self._events.retrieve_all(), anchor)
