"""Ask the policy and write the answer into the audit log."""

from collections.abc import Mapping

from psim_core.model.access import Action, TraceAccess, authorize
from psim_core.model.audit import AuditEntry, AuditObject, Caller
from psim_core.model.errors import AccessDeniedError
from psim_core.model.jobs import Requester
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
    ) -> Requester:
        """Return the caller with the role that counts, or record the refusal.

        A permission alone makes no event: the use case records what it did.

        Raises:
            HiddenTraceError: The caller may not know that the trace exists.
            AccessDeniedError: No role of the caller allows the action.
            TemporaryError: The caller is refused, but the log is not there.
        """
        try:
            role = authorize(caller.identity, action, trace)
        except AccessDeniedError:
            refused = _build_requester(caller, None)
            self.record(refused, action, target, result=AuditResult.DENIED)
            raise
        return _build_requester(caller, role)

    def record(  # noqa: PLR0913 - the fields of table G1-6
        self,
        requester: Requester,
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
                actor=requester.subject,
                actor_role=requester.role,
                actor_method=requester.method,
                # The exact type refuses an enumeration.
                action=str(action),
                object_kind=target.kind,
                object_id=target.object_id,
                result=result,
                reason=reason,
                origin_address=requester.origin_address,
                session_id=requester.session_id,
                details=details or {},
            )
        )


def _build_requester(caller: Caller, role: Role | None) -> Requester:
    return Requester(
        subject=caller.identity.subject,
        name=caller.identity.name,
        role=role,
        method=caller.method,
        origin_address=caller.origin_address,
        session_id=caller.identity.session_id,
    )
