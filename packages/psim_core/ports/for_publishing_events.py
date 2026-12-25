"""Port to the event channel."""

from typing import Protocol

from psim_core.model.jobs import JobEvent


class ForPublishingEvents(Protocol):
    """Send events to the browsers that listen (B.7.7)."""

    def publish(self, event: JobEvent) -> None:
        """Send one event. An event without a listener is lost."""
        ...
