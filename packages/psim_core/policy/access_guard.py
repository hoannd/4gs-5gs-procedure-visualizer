"""Ask the policy and write the answer into the audit log."""

from collections.abc import Mapping

from psim_core.model.access import Action, TraceAccess, authorize
from psim_core.model.audit import AuditEntry, AuditObject, Caller
from psim_core.model.errors import AccessDeniedError
from psim_core.model.jobs import Requester
from psim_core.model.review import ReviewPerson
from psim_core.model.vocabulary import AuditObjectKind, AuditResult, Role
from psim_core.policy.reviewer_rule import DECISIONS, ReviewerRule
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents


class AccessGuard:
    """What a use case needs for its permission and its audit event."""

    def __init__(
        self,
        events: ForStoringAuditEvents,
        time: ForReadingTime,
        reviewer_rule: ReviewerRule,
    ) -> None:
        """Take the audit log, the clock and the rule for the reviewers."""
        self._events = events
        self._time = time
        self._reviewer_rule = reviewer_rule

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
            AccessDeniedError: No role of the caller allows the action, or
                another account is the reviewer.
            TemporaryError: The caller is refused, but the log is not there.
        """
        try:
            role = authorize(caller.identity, action, trace)
            # Each role may read a published pack, also this one.
            if (
                role is Role.REVIEWER
                and action is not Action.VIEW_PUBLISHED_PACK
            ):
                self._reviewer_rule.check(
                    ReviewPerson.from_requester(caller.identity)
                )
        except AccessDeniedError:
            refused = _build_requester(caller, None)
            self.record(refused, action, target, result=AuditResult.DENIED)
            raise
        return _build_requester(caller, role)

    def claim_reviewer(self, requester: Requester) -> None:
        """Make a reviewer who decides something the only one.

        `record` does it too. A use case calls it when it changes something
        before its event.

        Raises:
            AccessDeniedError: Another account was faster.
        """
        person = ReviewPerson.from_requester(requester)
        if self._reviewer_rule.claim(person, self._time.read()):
            self.record(
                requester,
                "claim_reviewer_role",
                AuditObject(
                    kind=AuditObjectKind.ACCOUNT, object_id=requester.subject
                ),
            )

    def check_two_people(
        self,
        requester: Requester,
        preparer: ReviewPerson,
        approver: ReviewPerson,
        target: AuditObject,
    ) -> None:
        """Refuse an approval that PSIM_FOUR_EYES does not allow.

        Raises:
            SamePersonError: The preparer is the approver. The log has it.
        """
        try:
            self._reviewer_rule.check_two_people(preparer, approver)
        except AccessDeniedError:
            self.record(
                requester,
                Action.APPROVE_PACK,
                target,
                result=AuditResult.DENIED,
            )
            raise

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
            AccessDeniedError: It is a decision of a reviewer, and another
                account became the reviewer a moment ago.
        """
        if (
            requester.role is Role.REVIEWER
            and action in DECISIONS
            and result is AuditResult.OK
        ):
            self.claim_reviewer(requester)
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
