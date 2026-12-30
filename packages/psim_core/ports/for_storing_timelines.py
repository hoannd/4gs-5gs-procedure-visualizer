"""Port to the tables of S5, the UE Contexts and the UE Timeline."""

from collections.abc import Iterable, Sequence
from typing import Protocol

from psim_core.model import CorrelationRun, DecodeManifest, UEContext
from psim_core.model.timeline import TimelineEntry


class ForStoringTimelines(Protocol):
    """Write and read the result of one correlation (table C6-6)."""

    def store(
        self,
        manifest: DecodeManifest,
        run: CorrelationRun,
        contexts: Sequence[UEContext],
        timeline: Iterable[TimelineEntry],
    ) -> None:
        """Write the two tables and `correlation.json` in one operation."""
        ...

    def retrieve(
        self,
        manifest: DecodeManifest,
        correlation_rev: str,
        ue_id: str | None = None,
    ) -> Iterable[TimelineEntry]:
        """Return the timeline in the order in which S5 wrote it.

        Args:
            manifest: The manifest that has the correlation.
            correlation_rev: The correlation.
            ue_id: The UE whose messages to return. None means all messages.

        Raises:
            NotFoundError: The manifest has no such correlation.
        """
        ...
