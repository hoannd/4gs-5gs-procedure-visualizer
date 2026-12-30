"""Show the messages of a correlation that belong to no UE."""

from psim_core.correlation.node_timelines import list_node_timelines
from psim_core.model import MessageKey
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_timelines import ForStoringTimelines


class RetrieveNodeTimelinesUseCase:
    """Read the timeline of each node. It writes nothing."""

    def __init__(
        self,
        index: ForIndexingMessages,
        timelines: ForStoringTimelines,
        entries: ForStoringCatalogEntries,
    ) -> None:
        """Take the ports."""
        self._index = index
        self._timelines = timelines
        self._entries = entries

    def execute(
        self, correlation_rev: str
    ) -> dict[str, tuple[MessageKey, ...]]:
        """Return the messages of each node, in the order of the trace.

        Raises:
            NotFoundError: The correlation does not exist.
        """
        correlation = self._entries.retrieve_correlation(correlation_rev)
        manifest = self._entries.retrieve_manifest(
            correlation.inputs.manifest_id
        )
        return list_node_timelines(
            {item.key: item for item in self._index.retrieve(manifest)},
            self._timelines.retrieve(manifest, correlation_rev),
        )
