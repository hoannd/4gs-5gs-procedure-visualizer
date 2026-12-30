"""Show what S2 found in a trace."""

from typing import NamedTuple

from psim_core.model.access import Action
from psim_core.model.artifact_paths import (
    get_ingest_report_path,
    get_probe_report_path,
    get_topology_draft_path,
)
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import NotFoundError
from psim_core.model.topology_draft import TopologyDraft
from psim_core.model.trace_reports import IngestReport, ProbeReport
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import read_trace_access
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class ProbeDetails(NamedTuple):
    """The report of S1, the last one of S2, and the nodes that it suggests."""

    ingest: IngestReport
    report: ProbeReport
    topology_draft: TopologyDraft


class ReadProbeUseCase:
    """Return what a person must know before a Decode Manifest (E.5.1)."""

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

    def execute(self, trace_id: str, caller: Caller) -> ProbeDetails:
        """Return the two reports and the draft.

        Raises:
            NotFoundError: The trace does not exist, or the caller may not
                know that it exists. Or no job of S2 is complete.
            AccessDeniedError: No role of the caller allows it.
        """
        self._guard.check(
            caller,
            Action.RUN_PIPELINE,
            AuditObject(kind=AuditObjectKind.TRACE, object_id=trace_id),
            read_trace_access(self._entries, trace_id),
        )
        try:
            found = self._entries.retrieve_probe_reference(trace_id)
        except NotFoundError:
            raise NotFoundError("the trace has no Probe report yet") from None
        ingest = self._artifacts.retrieve(get_ingest_report_path(trace_id))
        report = self._artifacts.retrieve(
            get_probe_report_path(trace_id, found.probe_key)
        )
        draft = self._artifacts.retrieve(
            get_topology_draft_path(trace_id, found.probe_key, found.draft_key)
        )
        return ProbeDetails(
            IngestReport.from_json(ingest),
            ProbeReport.from_json(report),
            TopologyDraft.from_json(draft),
        )
