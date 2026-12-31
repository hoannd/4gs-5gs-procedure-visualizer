"""How many requests one person may send (SAD G.1.5)."""

import math
from dataclasses import dataclass
from datetime import datetime
from threading import Lock
from typing import Final

from psim_core.model.errors import RateLimitError
from psim_core.ports.for_reading_time import ForReadingTime

_KNOWN_PEOPLE: Final = 1000


@dataclass(frozen=True, slots=True)
class RateLimit:
    """A number of requests at once, and how fast new ones become possible."""

    burst: int
    per_second: float


# An upload has a part of 4 MiB at most each 50 ms, and a page of Studio sends
# about ten requests.
REQUEST_LIMIT: Final = RateLimit(burst=200, per_second=20)
# Each of these jobs can take all processors for minutes.
JOB_LIMIT: Final = RateLimit(burst=30, per_second=0.5)


@dataclass(slots=True)
class _Account:
    left: float
    at: datetime


class RequestRates:
    """Count the requests of each person, in the memory of one process."""

    def __init__(self, time: ForReadingTime, limit: RateLimit) -> None:
        """Take the clock and the limit of one person."""
        self._time = time
        self._limit = limit
        self._accounts: dict[str, _Account] = {}
        self._lock = Lock()

    def take(self, subject: str) -> None:
        """Count one request.

        Raises:
            RateLimitError: The person must wait.
        """
        now = self._time.read()
        with self._lock:
            if len(self._accounts) >= _KNOWN_PEOPLE:
                self._forget_quiet_people(now)
            account = self._accounts.setdefault(
                subject, _Account(self._limit.burst, now)
            )
            account.left = self._count_left(account, now)
            account.at = now
            if account.left < 1:
                missing = (1 - account.left) / self._limit.per_second
                raise RateLimitError(math.ceil(missing))
            account.left -= 1

    def _count_left(self, account: _Account, now: datetime) -> float:
        # Somebody can set the clock back.
        seconds = max(0.0, (now - account.at).total_seconds())
        new = account.left + seconds * self._limit.per_second
        return min(self._limit.burst, new)

    def _forget_quiet_people(self, now: datetime) -> None:
        self._accounts = {
            subject: account
            for subject, account in self._accounts.items()
            if self._count_left(account, now) < self._limit.burst
        }
