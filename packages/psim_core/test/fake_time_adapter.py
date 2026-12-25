from datetime import datetime


class FakeTimeAdapter:
    """Return the time that the test sets."""

    def __init__(self, now: datetime) -> None:
        self.now = now

    def read(self) -> datetime:
        return self.now
