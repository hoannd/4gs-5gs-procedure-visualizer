"""Keep the Topology Map that a person edits."""

from typing import Final

from psim_core.model import TopologyMap
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.catalog import SavedTopology
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import (
    check_not_purged,
    read_trace_access,
)
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)

# What the person did, for the audit log. The permission is that of a run.
_SAVE_TOPOLOGY: Final = "save_topology"


class SaveTopologyUseCase:
    """Store a map. It has no effect on a manifest that is there already."""

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        guard: AccessGuard,
        time: ForReadingTime,
    ) -> None:
        """Take the catalog, the policy and the clock."""
        self._entries = entries
        self._guard = guard
        self._time = time

    def execute(self, topology: TopologyMap, caller: Caller) -> SavedTopology:
        """Return the map as the catalog has it now. The last one counts.

        Raises:
            NotFoundError: The trace does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: Two nodes have the same address.
            ConflictError: Somebody deleted the trace.
        """
        trace_id = topology.trace
        target = AuditObject(kind=AuditObjectKind.TRACE, object_id=trace_id)
        requester = self._guard.check(
            caller,
            Action.RUN_PIPELINE,
            target,
            read_trace_access(self._entries, trace_id),
        )
        check_not_purged(self._entries.retrieve_trace(trace_id))
        topology.check_addresses()
        saved = SavedTopology(
            topology=topology,
            saved_by=requester.subject,
            saved_at=self._time.read(),
        )
        self._guard.record(
            requester,
            _SAVE_TOPOLOGY,
            target,
            details={"topology_rev": topology.compute_rev()},
        )
        self._entries.store_topology(saved)
        return saved
