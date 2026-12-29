"""Show the catalog entry of a trace."""

from collections.abc import Sequence
from typing import NamedTuple

from psim_core.model import Trace
from psim_core.model.access import Action, TraceAccess, TracePerson
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class TraceDetails(NamedTuple):
    """A trace and its people. The first custodian sent it first."""

    trace: Trace
    people: Sequence[TracePerson]


class ReadTraceUseCase:
    """Return a trace to a person who may see it."""

    def __init__(
        self, entries: ForStoringCatalogEntries, guard: AccessGuard
    ) -> None:
        """Take the catalog and the policy."""
        self._entries = entries
        self._guard = guard

    def execute(self, trace_id: str, caller: Caller) -> TraceDetails:
        """Return the trace and its people.

        Raises:
            NotFoundError: The trace does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
        """
        trace = self._entries.retrieve_trace(trace_id)
        people = self._entries.retrieve_trace_people(trace_id)
        self._guard.check(
            caller,
            Action.VIEW_TRACE,
            AuditObject(kind=AuditObjectKind.TRACE, object_id=trace_id),
            TraceAccess.build(trace, people),
        )
        return TraceDetails(trace, people)
