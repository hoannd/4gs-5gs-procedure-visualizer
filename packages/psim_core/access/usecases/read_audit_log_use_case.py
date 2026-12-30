"""Show the audit log to an administrator."""

from collections.abc import Sequence
from typing import Final

from psim_core.model.access import Action
from psim_core.model.audit import AuditEvent, AuditObject, AuditQuery, Caller
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents

_LOG_OBJECT: Final = AuditObject(
    kind=AuditObjectKind.SYSTEM, object_id="audit_log"
)


class ReadAuditLogUseCase:
    """Return one page of the log (SAD G.1.4)."""

    def __init__(
        self, events: ForStoringAuditEvents, guard: AccessGuard
    ) -> None:
        """Take the audit log and the policy."""
        self._events = events
        self._guard = guard

    def execute(
        self, query: AuditQuery, caller: Caller
    ) -> Sequence[AuditEvent]:
        """Return the events that the query allows, the newest one first.

        Raises:
            AccessDeniedError: The caller is not an administrator.
        """
        self._guard.check(caller, Action.READ_AUDIT_LOG, _LOG_OBJECT)
        return self._events.retrieve_newest(query)
