"""Clock of the machine."""

from datetime import UTC, datetime


class SystemTimeAdapter:
    """Adapter of ForReadingTime."""

    def read(self) -> datetime:
        """Return the time now, in UTC."""
        return datetime.now(UTC)
