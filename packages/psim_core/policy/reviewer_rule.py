"""Who may use the role Reviewer (decision D-5, SAD G.1.2)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Final

from psim_core.model.access import Action
from psim_core.model.errors import AccessDeniedError, SamePersonError
from psim_core.model.review import ReviewPerson
from psim_core.ports.for_storing_reviewer import ForStoringReviewer

# The first account that completes one of these is the reviewer from then on.
# To look at something, or to try and fail, makes nobody the reviewer.
DECISIONS: Final = frozenset(
    {
        Action.RETURN_REVIEW,
        Action.APPROVE_PACK,
        Action.PUBLISH_PACK,
        Action.WITHDRAW_PACK,
        Action.SET_DEFAULT_PACK,
        Action.EXPORT_PACKS,
        Action.CHOOSE_RAW_PROFILE,
    }
)


@dataclass(frozen=True, slots=True)
class ReviewerRule:
    """One reviewer for all packs, or two people for each pack.

    The identity provider gives the roles, and PSIM cannot stop it. So PSIM
    refuses the second account when it uses the role.
    """

    reviewers: ForStoringReviewer
    # The setting PSIM_FOUR_EYES. With it, there can be many reviewers.
    has_four_eyes: bool = False

    def check(self, person: ReviewPerson) -> None:
        """Refuse a second reviewer.

        Raises:
            AccessDeniedError: Another account is the reviewer.
        """
        if self.has_four_eyes:
            return
        known = self.reviewers.retrieve()
        if known is not None and not known.is_same(person):
            raise AccessDeniedError(
                "another account is the reviewer, and there can be only one; "
                "an Admin can change it with `psim reviewer change`"
            )

    def claim(self, person: ReviewPerson, now: datetime) -> bool:
        """Make this person the reviewer when there is none.

        Returns:
            Whether the person is the reviewer only from now on.

        Raises:
            AccessDeniedError: Another account was faster.
        """
        if self.has_four_eyes:
            return False
        if self.reviewers.claim(person, now):
            return True
        self.check(person)
        return False

    def check_two_people(
        self, preparer: ReviewPerson, approver: ReviewPerson
    ) -> None:
        """Refuse an approval of the own work when the setting asks for it.

        Raises:
            SamePersonError: One person did both.
        """
        if self.has_four_eyes and approver.is_same(preparer):
            raise SamePersonError(
                "the person who prepared these bindings may not approve them, "
                "because PSIM_FOUR_EYES is on"
            )
