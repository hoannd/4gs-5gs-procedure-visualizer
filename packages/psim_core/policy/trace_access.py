"""Read who belongs to a trace, and whether it is still there."""

from psim_core.model import Trace
from psim_core.model.access import Action, TraceAccess, authorize
from psim_core.model.audit import Caller
from psim_core.model.errors import AccessDeniedError, ConflictError
from psim_core.model.vocabulary import TraceStatus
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


def can_view_trace(
    entries: ForStoringCatalogEntries, trace: Trace, caller: Caller
) -> bool:
    """Tell whether a trace may be in a list for this person.

    It does not go through the guard: nobody asked for this trace, so its
    absence is no refusal, and the audit log gets no event.
    """
    try:
        authorize(
            caller.identity,
            Action.VIEW_TRACE,
            TraceAccess.build(
                trace, entries.retrieve_trace_people(trace.trace_id)
            ),
        )
    except AccessDeniedError:
        return False
    return True


def check_not_purged(trace: Trace) -> None:
    """Refuse new data for a trace that somebody deleted.

    Raises:
        ConflictError: The trace is purged. That is its last state (C.1.5).
    """
    if trace.status is TraceStatus.PURGED:
        raise ConflictError(
            f"{trace.trace_id} was deleted, and it cannot come back"
        )
