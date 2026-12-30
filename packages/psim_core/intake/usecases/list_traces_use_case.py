"""List the traces that a person may see."""

from datetime import UTC, datetime
from typing import Final

from psim_core.intake.usecases.read_trace_use_case import TraceDetails
from psim_core.model.access import Action, TraceAccess, authorize
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import AccessDeniedError
from psim_core.model.paging import Page, PageRequest, cut_page
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)

_TRACE_LIST: Final = AuditObject(
    kind=AuditObjectKind.SYSTEM, object_id="trace_list"
)
_NO_TIME: Final = datetime.min.replace(tzinfo=UTC)


class ListTracesUseCase:
    """Return the entries of the catalog, the trace that came last first."""

    def __init__(
        self, entries: ForStoringCatalogEntries, guard: AccessGuard
    ) -> None:
        """Take the catalog and the policy."""
        self._entries = entries
        self._guard = guard

    def execute(self, page: PageRequest, caller: Caller) -> Page[TraceDetails]:
        """Return one page. It says nothing about the traces it leaves out.

        Raises:
            AccessDeniedError: No role of the caller works with traces.
            InputDataError: The cursor does not fit.
        """
        self._guard.check(caller, Action.LIST_TRACES, _TRACE_LIST)
        found = [
            details
            for trace in self._entries.retrieve_traces()
            if _is_visible(
                details := TraceDetails(
                    trace, self._entries.retrieve_trace_people(trace.trace_id)
                ),
                caller,
            )
        ]
        # The sort is stable, so the ID decides between equal times. A trace
        # from the command line has no people, and comes last.
        found.sort(key=_get_time, reverse=True)
        return cut_page(found, lambda item: item.trace.trace_id, page)


def _is_visible(details: TraceDetails, caller: Caller) -> bool:
    # Not through the guard: nobody asked for this trace, so its absence is
    # no refusal, and the audit log gets no event.
    try:
        authorize(
            caller.identity,
            Action.VIEW_TRACE,
            TraceAccess.build(details.trace, details.people),
        )
    except AccessDeniedError:
        return False
    return True


def _get_time(details: TraceDetails) -> datetime:
    return max((person.since for person in details.people), default=_NO_TIME)
