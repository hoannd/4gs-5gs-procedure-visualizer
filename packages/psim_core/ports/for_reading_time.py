"""Port to the clock."""

from datetime import datetime
from typing import Protocol


class ForReadingTime(Protocol):
    """Read the time, so that a test can set it."""

    def read(self) -> datetime:
        """Return the time now, in UTC and with its time zone."""
        ...
