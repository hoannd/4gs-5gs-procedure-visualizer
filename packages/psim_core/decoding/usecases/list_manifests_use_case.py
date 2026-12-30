"""List the Decode Manifests of a trace with their results."""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass

from psim_core.model import DecodeReport, DetectionRun
from psim_core.model.access import Action
from psim_core.model.artifact_paths import (
    DECODE_REPORT_FILE,
    get_manifest_directory,
)
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.catalog import CatalogedManifest
from psim_core.model.errors import NotFoundError
from psim_core.model.paging import Page, PageRequest, cut_page
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import read_trace_access
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


@dataclass(frozen=True, slots=True)
class ManifestSummary:
    """One line of the list on the page of a trace (E.5.1)."""

    entry: CatalogedManifest
    # None until S4 is complete.
    report: DecodeReport | None
    # The current run. None until S6 is complete.
    detection: DetectionRun | None
    # Instances of the current detection, by variant.
    variants: Mapping[str, int]


class ListManifestsUseCase:
    """Return what each choice of a person gave."""

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
    ) -> None:
        """Take the catalog, the Evidence Store and the policy."""
        self._entries = entries
        self._artifacts = artifacts
        self._guard = guard

    def execute(
        self, trace_id: str, page: PageRequest, caller: Caller
    ) -> Page[ManifestSummary]:
        """Return one page, the newest manifest first.

        Raises:
            NotFoundError: The trace does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: The cursor does not fit.
        """
        self._guard.check(
            caller,
            Action.RUN_PIPELINE,
            AuditObject(kind=AuditObjectKind.TRACE, object_id=trace_id),
            read_trace_access(self._entries, trace_id),
        )
        found = cut_page(
            self._entries.retrieve_trace_manifests(trace_id),
            lambda item: item.manifest.manifest_id,
            page,
        )
        return Page(
            [self._summarize(trace_id, item) for item in found.items],
            found.next_cursor,
        )

    def _summarize(
        self, trace_id: str, entry: CatalogedManifest
    ) -> ManifestSummary:
        manifest_id = entry.manifest.manifest_id
        detection = self._find_detection(manifest_id)
        variants: Counter[str] = Counter()
        if detection:
            variants.update(
                item.variant_key
                for item in self._entries.retrieve_instances(
                    detection.detection_rev
                )
            )
        return ManifestSummary(
            entry=entry,
            report=self._find_report(trace_id, manifest_id),
            detection=detection,
            variants=dict(sorted(variants.items())),
        )

    def _find_detection(self, manifest_id: str) -> DetectionRun | None:
        try:
            return self._entries.retrieve_current_detection(manifest_id)
        except NotFoundError:
            return None

    def _find_report(
        self, trace_id: str, manifest_id: str
    ) -> DecodeReport | None:
        directory = get_manifest_directory(trace_id, manifest_id)
        try:
            data = self._artifacts.retrieve(directory / DECODE_REPORT_FILE)
        except NotFoundError:
            return None
        return DecodeReport.from_json(data)
