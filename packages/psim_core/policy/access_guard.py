"""Ask the policy and write the answer into the audit log."""

from collections.abc import Mapping

from psim_core.model.access import Action, TraceAccess, authorize
from psim_core.model.audit import AuditEntry, AuditObject, Caller
from psim_core.model.errors import AccessDeniedError
from psim_core.model.vocabulary import AuditResult, Role
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents


class AccessGuard:
    """What a use case needs for its permission and its audit event."""

    def __init__(
        self, events: ForStoringAuditEvents, time: ForReadingTime
    ) -> None:
        """Take the audit log and the clock."""
        self._events = events
        self._time = time

    def check(
        self,
        caller: Caller,
        action: Action,
        target: AuditObject,
        trace: TraceAccess | None = None,
    ) -> Role:
        """Return the role that allows the action, or record the refusal.

        A permission alone makes no event: the use case records what it did.

        Raises:
            HiddenTraceError: The caller may not know that the trace exists.
            AccessDeniedError: No role of the caller allows the action.
            TemporaryError: The caller is refused, but the log is not there.
        """
        try:
            return authorize(caller.identity, action, trace)
        except AccessDeniedError:
            self.record(caller, None, action, target, result=AuditResult.DENIED)
            raise

    def record(  # noqa: PLR0913 - the fields of table G1-6
        self,
        caller: Caller,
        role: Role | None,
        action: str,
        target: AuditObject,
        *,
        result: AuditResult = AuditResult.OK,
        reason: str | None = None,
        details: Mapping[str, str | int | bool] | None = None,
    ) -> None:
        """Add an event. Without the event, the operation must fail too.

        Raises:
            TemporaryError: The log cannot take the event now.
        """
        self._events.store(
            AuditEntry(
                at=self._time.read(),
                actor=caller.identity.subject,
                actor_role=role,
                actor_method=caller.method,
                # The exact type refuses an enumeration.
                action=str(action),
                object_kind=target.kind,
                object_id=target.object_id,
                result=result,
                reason=reason,
                origin_address=caller.origin_address,
                session_id=caller.session_id,
                details=details or {},
            )
        )
