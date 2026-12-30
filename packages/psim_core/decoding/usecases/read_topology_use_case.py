"""Show the Topology Map that a person saved for a trace."""

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.catalog import SavedTopology
from psim_core.model.errors import NotFoundError
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import read_trace_access
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class ReadTopologyUseCase:
    """Return the edited map to a person who may run the pipeline."""

    def __init__(
        self, entries: ForStoringCatalogEntries, guard: AccessGuard
    ) -> None:
        """Take the catalog and the policy."""
        self._entries = entries
        self._guard = guard

    def execute(self, trace_id: str, caller: Caller) -> SavedTopology | None:
        """Return the map, or None when nobody saved one.

        Raises:
            NotFoundError: The trace does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
        """
        self._guard.check(
            caller,
            Action.RUN_PIPELINE,
            AuditObject(kind=AuditObjectKind.TRACE, object_id=trace_id),
            read_trace_access(self._entries, trace_id),
        )
        try:
            return self._entries.retrieve_topology(trace_id)
        except NotFoundError:
            return None
