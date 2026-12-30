"""Port to the one account that holds the role Reviewer (SAD G.1.2)."""

from datetime import datetime
from typing import Protocol

from psim_core.model.review import ReviewPerson


class ForStoringReviewer(Protocol):
    """Keep one account at most."""

    def claim(self, person: ReviewPerson, since: datetime) -> bool:
        """Keep this account when there is none yet.

        Two people can ask at the same time, and only one of them gets True.
        """
        ...

    def store(self, person: ReviewPerson, since: datetime) -> None:
        """Keep this account in the place of the known one."""
        ...

    def retrieve(self) -> ReviewPerson | None:
        """Return the account, or None before the first one."""
        ...
