"""Read who belongs to a trace."""

from psim_core.model.access import TraceAccess
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


def read_trace_access(
    entries: ForStoringCatalogEntries, trace_id: str
) -> TraceAccess:
    """Return what the policy needs to know about a trace.

    Raises:
        NotFoundError: The catalog does not have the trace.
    """
    return TraceAccess.build(
        entries.retrieve_trace(trace_id),
        entries.retrieve_trace_people(trace_id),
    )
