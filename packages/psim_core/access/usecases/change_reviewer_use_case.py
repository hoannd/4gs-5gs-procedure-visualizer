"""Give the role Reviewer to another account (decision D-5)."""

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller, check_reason
from psim_core.model.errors import InputDataError
from psim_core.model.review import ReviewPerson
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_reviewer import ForStoringReviewer


class ChangeReviewerUseCase:
    """Name the one account that may approve and publish.

    The identity provider must give the role to this account too.
    """

    def __init__(
        self,
        reviewers: ForStoringReviewer,
        guard: AccessGuard,
        time: ForReadingTime,
    ) -> None:
        """Take the store of the account, the policy and the clock."""
        self._reviewers = reviewers
        self._guard = guard
        self._time = time

    def execute(self, login: str, reason: str, caller: Caller) -> bool:
        """Change the account.

        Args:
            login: The login name, or the subject of the account.
            reason: Why it changes, for the audit log.
            caller: Who asks.

        Returns:
            False when the account is the reviewer already.

        Raises:
            AccessDeniedError: The caller is not an Admin.
            InputDataError: The name or the reason is not allowed.
        """
        name = login.strip()
        if not name:
            raise InputDataError("name the account of the reviewer")
        target = AuditObject(kind=AuditObjectKind.ACCOUNT, object_id=name)
        requester = self._guard.check(caller, Action.CHANGE_REVIEWER, target)
        text = check_reason(reason)
        person = ReviewPerson(subject=name, name=name)
        known = self._reviewers.retrieve()
        if known is not None and known.is_same(person):
            return False
        # First: a change without an event is worse than an event alone.
        self._guard.record(
            requester, Action.CHANGE_REVIEWER, target, reason=text
        )
        self._reviewers.store(person, self._time.read())
        return True
