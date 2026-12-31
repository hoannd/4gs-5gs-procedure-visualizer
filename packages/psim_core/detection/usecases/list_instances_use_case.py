"""List the Procedure Instances of a manifest."""

from dataclasses import dataclass

from psim_core.detection.instance_ranking import RankedInstance
from psim_core.detection.usecases.rank_instances_use_case import (
    RankInstancesUseCase,
)
from psim_core.model import DetectionRun
from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.errors import NotFoundError
from psim_core.model.paging import Page, PageRequest, cut_page
from psim_core.model.vocabulary import InputKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_manifest
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


@dataclass(frozen=True, slots=True)
class InstanceQuery:
    """Which instances a person wants. None means that it does not count."""

    # The detection. None means the current one of the manifest.
    detection_rev: str | None = None
    variant_key: str | None = None
    # The whole outcome, or its part before `::`.
    outcome: str | None = None
    min_confidence: float = 0

    def fits(self, ranked: RankedInstance) -> bool:
        """Tell whether the person wants this instance."""
        item = ranked.instance
        return (
            self.variant_key in {None, item.variant_key}
            and self.outcome
            in {None, item.outcome, item.outcome.partition("::")[0]}
            and item.confidence.score >= self.min_confidence
        )


@dataclass(frozen=True, slots=True)
class InstanceList:
    """What PSIM says about the whole trace, and one page of instances."""

    trace_id: str
    detection: DetectionRun
    input_kind: InputKind
    # The filters do not change it. None when a person must choose.
    proposed_id: str | None
    page: Page[RankedInstance]


class ListInstancesUseCase:
    """Return the instances in the order of `psim detect` (C.7.6)."""

    def __init__(
        self,
        ranking: RankInstancesUseCase,
        entries: ForStoringCatalogEntries,
        guard: AccessGuard,
    ) -> None:
        """Take the ranking, the catalog and the policy."""
        self._ranking = ranking
        self._entries = entries
        self._guard = guard

    def execute(
        self,
        manifest_id: str,
        query: InstanceQuery,
        page: PageRequest,
        caller: Caller,
    ) -> InstanceList:
        """Return the instances that fit, the best one of a variant first.

        Raises:
            NotFoundError: The manifest does not exist, or the caller may not
                know that it exists. Or it has no such detection.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: The cursor does not fit.
        """
        access = check_manifest(
            manifest_id, caller, Action.VIEW_TRACE, self._guard, self._entries
        )
        run = self._find_run(manifest_id, query.detection_rev)
        overview = self._ranking.execute(run.detection_rev)
        proposed = overview.proposed
        return InstanceList(
            trace_id=access.manifest.inputs.trace_id,
            detection=run,
            input_kind=overview.input_kind,
            proposed_id=proposed.instance_id if proposed else None,
            page=cut_page(
                [item for item in overview.instances if query.fits(item)],
                lambda item: item.instance.instance_id,
                page,
            ),
        )

    def _find_run(self, manifest_id: str, revision: str | None) -> DetectionRun:
        if revision is None:
            return self._entries.retrieve_current_detection(manifest_id)
        missing = NotFoundError(f"{manifest_id} has no detection {revision}")
        try:
            run = self._entries.retrieve_detection(revision)
        except NotFoundError:
            raise missing from None
        correlation = self._entries.retrieve_correlation(
            run.inputs.correlation_rev
        )
        if correlation.inputs.manifest_id != manifest_id:
            raise missing
        return run
