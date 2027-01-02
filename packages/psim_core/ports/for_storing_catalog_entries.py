"""Port to the catalog (tables of SAD B5-7)."""

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol

from psim_core.model import (
    Binding,
    ContentRevision,
    CorrelationRun,
    DecodeManifest,
    DetectionRun,
    KeyReference,
    MessageKey,
    ProcedureInstance,
    Trace,
    UEContext,
)
from psim_core.model.access import TracePerson
from psim_core.model.catalog import (
    CatalogedDetection,
    CatalogedManifest,
    CatalogedPack,
    SavedTopology,
)
from psim_core.model.jobs import JobId, JobOutcome
from psim_core.model.review import BindingReview
from psim_core.model.trace_reports import ProbeReference
from psim_core.model.vocabulary import PackStatus, ReviewState, TraceStatus


class ForStoringCatalogEntries(Protocol):
    """Keep the entities that a person filters or changes in the Studio.

    To store an equal immutable entity again has no effect. Each `store`
    raises ConflictError when the catalog has the same identifier with other
    data, and NotFoundError when an entity that it refers to is missing.
    Each `retrieve` of one entity raises NotFoundError when it is missing.
    """

    def store_trace(self, trace: Trace) -> None:
        """Add a trace. The status of a trace that is there stays."""
        ...

    def store_trace_status(self, trace_id: str, status: TraceStatus) -> None:
        """Change the status of a trace."""
        ...

    def retrieve_trace(self, trace_id: str) -> Trace:
        """Return one trace."""
        ...

    def retrieve_traces(self) -> Sequence[Trace]:
        """Return all traces in the order of their IDs."""
        ...

    def store_trace_person(self, trace_id: str, person: TracePerson) -> None:
        """Put a person on the list of a trace.

        The first time stays when the person is there in this role already.
        """
        ...

    def retrieve_trace_people(self, trace_id: str) -> Sequence[TracePerson]:
        """Return the people of a trace, the first one first.

        A trace that is missing has no people.
        """
        ...

    def store_probe_reference(
        self, trace_id: str, reference: ProbeReference
    ) -> None:
        """Keep which files S2 wrote. It replaces an older reference."""
        ...

    def retrieve_probe_reference(self, trace_id: str) -> ProbeReference:
        """Return which files S2 wrote last for a trace."""
        ...

    def store_topology(self, saved: SavedTopology) -> None:
        """Keep the edited Topology Map. It replaces that of its trace."""
        ...

    def retrieve_topology(self, trace_id: str) -> SavedTopology:
        """Return the Topology Map that a person saved last for a trace."""
        ...

    def store_key_reference(self, key: KeyReference) -> None:
        """Add the kind and the scope of a key, never its value."""
        ...

    def retrieve_key_reference(self, key_id: str) -> KeyReference:
        """Return the kind and the scope of one key."""
        ...

    def retrieve_trace_keys(self, trace_id: str) -> Sequence[KeyReference]:
        """Return the keys that belong to this trace only, by their IDs."""
        ...

    def store_manifest(
        self, manifest: DecodeManifest, created_by: str, created_at: datetime
    ) -> None:
        """Add a Decode Manifest and its links to the keys."""
        ...

    def retrieve_manifest(self, manifest_id: str) -> DecodeManifest:
        """Return one Decode Manifest."""
        ...

    def retrieve_trace_manifests(
        self, trace_id: str
    ) -> Sequence[CatalogedManifest]:
        """Return the manifests of a trace, the newest one first."""
        ...

    def retrieve_instance_manifest(self, instance_id: str) -> DecodeManifest:
        """Return the Decode Manifest behind a Procedure Instance."""
        ...

    def store_correlation(
        self, run: CorrelationRun, contexts: Sequence[UEContext]
    ) -> None:
        """Add a correlation and make it the current one of its manifest."""
        ...

    def retrieve_correlation(self, correlation_rev: str) -> CorrelationRun:
        """Return one correlation."""
        ...

    def retrieve_current_correlation(self, manifest_id: str) -> CorrelationRun:
        """Return the correlation whose UEs the Studio lists."""
        ...

    def store_detection(
        self,
        run: DetectionRun,
        instances: Sequence[ProcedureInstance],
        detected_at: datetime | None = None,
    ) -> None:
        """Add a detection and make it the current one of its manifest.

        A run that the catalog has already keeps its first time.
        """
        ...

    def retrieve_detections(
        self, manifest_id: str
    ) -> Sequence[CatalogedDetection]:
        """Return the detections of a manifest, the newest one first.

        Those without a time come last.
        """
        ...

    def retrieve_detection(self, detection_rev: str) -> DetectionRun:
        """Return one detection."""
        ...

    def retrieve_current_detection(self, manifest_id: str) -> DetectionRun:
        """Return the detection whose instances the Studio lists."""
        ...

    def retrieve_contexts(self, correlation_rev: str) -> Sequence[UEContext]:
        """Return the UE Contexts of a correlation in the order of their IDs."""
        ...

    def retrieve_instances(
        self, detection_rev: str
    ) -> Sequence[ProcedureInstance]:
        """Return the instances of a detection in the order of their IDs."""
        ...

    def retrieve_instance(self, instance_id: str) -> ProcedureInstance:
        """Return one Procedure Instance."""
        ...

    def store_manual_instance(self, instance: ProcedureInstance) -> None:
        """Add an instance that a person made to a detection that is there.

        Raises:
            NotFoundError: The detection or the UE does not exist.
            ConflictError: Another instance has this ID already.
        """
        ...

    def store_content_revision(self, revision: ContentRevision) -> None:
        """Add a build of the content, or keep the one that is there.

        Two jobs can add the same build at the same time, each with its own
        `built_at`. The time of the first one stays.

        Raises:
            ConflictError: The build that is there has other variants.
        """
        ...

    def retrieve_content_revision(self, content_rev: str) -> ContentRevision:
        """Return one build of the content."""
        ...

    def store_bindings(self, bindings: Sequence[Binding]) -> None:
        """Add bindings. A draft replaces the older draft of its step.

        Raises:
            ConflictError: A binding is published or superseded, and the new
                one changes more than its review status.
        """
        ...

    def retrieve_bindings(
        self, instance_id: str, content_rev: str
    ) -> Sequence[Binding]:
        """Return the bindings of an instance in the order of the steps."""
        ...

    def retrieve_bound_keys(self, instance_id: str) -> Sequence[MessageKey]:
        """Return each message key of the bindings once, in trace order."""
        ...

    def store_review(
        self, review: BindingReview, replaces: BindingReview | None
    ) -> None:
        """Change the review of a binding set.

        Args:
            review: The new review.
            replaces: The review that the caller read, or None.

        Raises:
            ConflictError: Somebody else changed the review after that.
        """
        ...

    def retrieve_review(
        self, instance_id: str, content_rev: str
    ) -> BindingReview:
        """Return the review of the bindings of an instance."""
        ...

    def retrieve_reviews(self, state: ReviewState) -> Sequence[BindingReview]:
        """Return the reviews in a state, the one that waits longest first."""
        ...

    def store_pack(self, pack: CatalogedPack) -> None:
        """Add an Evidence Pack. The status of a pack that is there stays."""
        ...

    def store_pack_status(self, pack_id: str, status: PackStatus) -> None:
        """Change the status of a pack."""
        ...

    def retrieve_pack(self, pack_id: str) -> CatalogedPack:
        """Return one Evidence Pack."""
        ...

    def retrieve_packs(self, trace_id: str) -> Sequence[CatalogedPack]:
        """Return the packs of a trace in the order of their numbers."""
        ...

    def retrieve_pack_trace(self, pack_id: str) -> str:
        """Return the trace of a pack, also when the trace is purged.

        Raises:
            NotFoundError: The catalog does not have the pack.
        """
        ...

    def purge_trace(
        self, trace_id: str, kept_packs: Sequence[CatalogedPack]
    ) -> None:
        """Delete the rows of a trace in one step, and set it to `purged`.

        The row of the trace stays, and the rows of the packs that the caller
        names. The outcomes of its jobs go before this, and the audit log
        is not a part of it.

        Args:
            trace_id: The trace.
            kept_packs: Packs that stay, as they are from now on.
        """
        ...

    def store_job_outcome(self, outcome: JobOutcome) -> None:
        """Keep the outcome of a job. It replaces that of an older run."""
        ...

    def retrieve_job_outcome(self, job_id: JobId) -> JobOutcome:
        """Return the outcome of the last run of a job."""
        ...

    def remove_job_outcome(self, job_id: JobId) -> None:
        """Delete the outcome of a job. A missing one is not an error."""
        ...
