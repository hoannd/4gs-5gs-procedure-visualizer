from datetime import datetime

from psim_core.model.review import ReviewPerson


class FakeReviewerAdapter:
    """The account of the reviewer in memory."""

    def __init__(self) -> None:
        self._person: ReviewPerson | None = None

    def claim(self, person: ReviewPerson, since: datetime) -> bool:
        if self._person is not None:
            return False
        self.store(person, since)
        return True

    def store(self, person: ReviewPerson, since: datetime) -> None:
        del since
        self._person = person

    def retrieve(self) -> ReviewPerson | None:
        return self._person
