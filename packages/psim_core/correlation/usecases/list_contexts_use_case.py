"""List the UEs of a correlation."""

from dataclasses import dataclass

from psim_core.model import CorrelationRun, UEContext
from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.errors import NotFoundError
from psim_core.model.paging import Page, PageRequest, cut_page
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_manifest
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


@dataclass(frozen=True, slots=True)
class ContextQuery:
    """Which UEs a person looks for. None means that it does not count."""

    # The correlation. None means the current one of the manifest.
    correlation_rev: str | None = None
    # The whole value, such as an IMSI or an IP address.
    identifier: str | None = None
    interface: str | None = None
    # A UE fits when it has a message between these times, in nanoseconds.
    start: int | None = None
    end: int | None = None

    def fits(self, context: UEContext) -> bool:
        """Tell whether a UE is one that the person looks for."""
        return (
            (
                self.identifier is None
                or any(
                    item.value == self.identifier
                    for item in context.identifiers
                )
            )
            and (self.interface is None or self.interface in context.interfaces)
            and (self.start is None or context.last_ts >= self.start)
            and (self.end is None or context.first_ts <= self.end)
        )


@dataclass(frozen=True, slots=True)
class ContextList:
    """The correlation, and one page of its UEs."""

    correlation: CorrelationRun
    page: Page[UEContext]


class ListContextsUseCase:
    """Return the UEs with their real identifiers (C.6.6)."""

    def __init__(
        self, entries: ForStoringCatalogEntries, guard: AccessGuard
    ) -> None:
        """Take the catalog and the policy."""
        self._entries = entries
        self._guard = guard

    def execute(
        self,
        manifest_id: str,
        query: ContextQuery,
        page: PageRequest,
        caller: Caller,
    ) -> ContextList:
        """Return the UEs that fit, in the order of their numbers.

        Raises:
            NotFoundError: The manifest does not exist, or the caller may not
                know that it exists. Or it has no such correlation.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: The cursor does not fit.
        """
        check_manifest(
            manifest_id, caller, Action.VIEW_TRACE, self._guard, self._entries
        )
        run = self._find_run(manifest_id, query.correlation_rev)
        contexts = [
            item
            for item in self._entries.retrieve_contexts(run.correlation_rev)
            if query.fits(item)
        ]
        return ContextList(
            run, cut_page(contexts, lambda item: item.ue_id, page)
        )

    def _find_run(
        self, manifest_id: str, revision: str | None
    ) -> CorrelationRun:
        if revision is None:
            return self._entries.retrieve_current_correlation(manifest_id)
        missing = NotFoundError(f"{manifest_id} has no correlation {revision}")
        try:
            run = self._entries.retrieve_correlation(revision)
        except NotFoundError:
            raise missing from None
        if run.inputs.manifest_id != manifest_id:
            raise missing
        return run
