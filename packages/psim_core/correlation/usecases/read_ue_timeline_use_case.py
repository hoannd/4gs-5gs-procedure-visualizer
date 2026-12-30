"""Show the messages of one UE."""

from dataclasses import dataclass

from psim_core.model import CorrelationRun, DecodeManifest, MessageRecord
from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.errors import NotFoundError
from psim_core.model.link_rules import LinkRuleKind, LinkStrength
from psim_core.model.paging import Page, PageRequest, cut_page
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_timelines import ForStoringTimelines


@dataclass(frozen=True, slots=True)
class TimelineQuery:
    """Which messages a person wants. None means that it does not count."""

    interface: str | None = None
    # The first and the last time, in nanoseconds.
    start: int | None = None
    end: int | None = None

    def fits(self, record: MessageRecord) -> bool:
        """Tell whether the person wants this message."""
        return (
            # A copy from another capture point is no message of its own.
            record.dup_of is None
            and self.interface in {None, record.interface}
            and (self.start is None or record.ts >= self.start)
            and (self.end is None or record.ts <= self.end)
        )


@dataclass(frozen=True, slots=True)
class LinkedMessage:
    """A message, and why S5 gave it to the UE."""

    record: MessageRecord
    link: LinkRuleKind | None
    strength: LinkStrength | None


class ReadUETimelineUseCase:
    """Join the UE Timeline with the Message Index."""

    def __init__(
        self,
        index: ForIndexingMessages,
        timelines: ForStoringTimelines,
        entries: ForStoringCatalogEntries,
        guard: AccessGuard,
    ) -> None:
        """Take the ports and the policy."""
        self._index = index
        self._timelines = timelines
        self._entries = entries
        self._guard = guard

    def execute(
        self,
        ue_id: str,
        query: TimelineQuery,
        page: PageRequest,
        caller: Caller,
    ) -> Page[LinkedMessage]:
        """Return the messages of the UE in the order of time.

        Raises:
            NotFoundError: The UE does not exist, or the caller may not know
                that it exists.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: The cursor does not fit.
        """
        manifest, _ = check_result(
            ue_id,
            lambda: self._find_manifest(ue_id),
            caller,
            Action.VIEW_TRACE,
            self._guard,
            self._entries,
        )
        links = {
            item.message_key: item
            for item in self._timelines.retrieve(
                manifest, self._find_run(ue_id).correlation_rev, ue_id
            )
        }
        messages = [
            LinkedMessage(
                record, links[record.key].link, links[record.key].strength
            )
            for record in self._index.retrieve(manifest, links)
            if query.fits(record)
        ]
        messages.sort(
            key=lambda item: (
                item.record.ts,
                item.record.frame,
                item.record.sub,
            )
        )
        return cut_page(messages, lambda item: item.record.key, page)

    def _find_manifest(self, ue_id: str) -> DecodeManifest:
        run = self._find_run(ue_id)
        contexts = self._entries.retrieve_contexts(run.correlation_rev)
        if all(item.ue_id != ue_id for item in contexts):
            raise NotFoundError(f"no UE {ue_id}")
        return self._entries.retrieve_manifest(run.inputs.manifest_id)

    def _find_run(self, ue_id: str) -> CorrelationRun:
        # The ID of a UE starts with the hash of its correlation (B.5.6).
        revision = ue_id.removeprefix("ue-").rpartition("-")[0]
        return self._entries.retrieve_correlation(f"cr-{revision}")
