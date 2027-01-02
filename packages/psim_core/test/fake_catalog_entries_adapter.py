from collections.abc import Collection, Mapping, Sequence
from datetime import datetime
from typing import Any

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
from psim_core.model.errors import ConflictError, NotFoundError
from psim_core.model.identifiers import parse_message_key, parse_run_counter
from psim_core.model.jobs import JobId, JobOutcome
from psim_core.model.review import BindingReview
from psim_core.model.trace_reports import ProbeReference
from psim_core.model.vocabulary import (
    PackStatus,
    ReviewState,
    ReviewStatus,
    TraceStatus,
)

_CLOSED = {ReviewStatus.PUBLISHED, ReviewStatus.SUPERSEDED}


def _get[V](items: Mapping[str, V], identifier: str) -> V:
    try:
        return items[identifier]
    except KeyError:
        raise NotFoundError(f"no entry {identifier}") from None


def _add[V](items: dict[str, V], identifier: str, item: V) -> None:
    if items.setdefault(identifier, item) != item:
        raise ConflictError(f"{identifier} has other data")


class FakeCatalogEntriesAdapter:
    """Keep the catalog in memory."""

    def __init__(self) -> None:
        self._traces: dict[str, Trace] = {}
        self._people: dict[str, dict[tuple[str, str], TracePerson]] = {}
        self._probes: dict[str, ProbeReference] = {}
        self._topologies: dict[str, SavedTopology] = {}
        self._keys: dict[str, KeyReference] = {}
        self._manifests: dict[str, DecodeManifest] = {}
        self._makers: dict[str, tuple[str, datetime]] = {}
        self._correlations: dict[str, CorrelationRun] = {}
        self._current_correlations: dict[str, CorrelationRun] = {}
        self._contexts: dict[str, UEContext] = {}
        self._detections: dict[str, DetectionRun] = {}
        self._current_detections: dict[str, DetectionRun] = {}
        self._detection_times: dict[str, datetime | None] = {}
        self._instances: dict[str, ProcedureInstance] = {}
        self._contents: dict[str, ContentRevision] = {}
        self._bindings: dict[tuple[str, str, str], Binding] = {}
        self._reviews: dict[tuple[str, str], BindingReview] = {}
        self._packs: dict[str, CatalogedPack] = {}
        self._pack_traces: dict[str, str] = {}
        self._outcomes: dict[JobId, JobOutcome] = {}

    def store_trace(self, trace: Trace) -> None:
        known = self._traces.get(trace.trace_id, trace)
        _add(
            self._traces,
            trace.trace_id,
            trace.model_copy(update={"status": known.status}),
        )

    def store_trace_status(self, trace_id: str, status: TraceStatus) -> None:
        trace = _get(self._traces, trace_id)
        self._traces[trace_id] = trace.model_copy(update={"status": status})

    def retrieve_trace(self, trace_id: str) -> Trace:
        return _get(self._traces, trace_id)

    def retrieve_traces(self) -> Sequence[Trace]:
        return [trace for _, trace in sorted(self._traces.items())]

    def store_trace_person(self, trace_id: str, person: TracePerson) -> None:
        self.retrieve_trace(trace_id)
        people = self._people.setdefault(trace_id, {})
        people.setdefault((person.subject, person.role), person)

    def retrieve_trace_people(self, trace_id: str) -> Sequence[TracePerson]:
        people = self._people.get(trace_id, {}).values()
        return sorted(
            people, key=lambda item: (item.since, item.subject, item.role)
        )

    def store_probe_reference(
        self, trace_id: str, reference: ProbeReference
    ) -> None:
        self.retrieve_trace(trace_id)
        self._probes[trace_id] = reference

    def retrieve_probe_reference(self, trace_id: str) -> ProbeReference:
        return _get(self._probes, trace_id)

    def store_topology(self, saved: SavedTopology) -> None:
        self.retrieve_trace(saved.topology.trace)
        self._topologies[saved.topology.trace] = saved

    def retrieve_topology(self, trace_id: str) -> SavedTopology:
        return _get(self._topologies, trace_id)

    def store_key_reference(self, key: KeyReference) -> None:
        _add(self._keys, key.key_id, key)

    def retrieve_key_reference(self, key_id: str) -> KeyReference:
        return _get(self._keys, key_id)

    def retrieve_trace_keys(self, trace_id: str) -> Sequence[KeyReference]:
        return [
            key
            for _, key in sorted(self._keys.items())
            if key.scope.get("trace") == trace_id
        ]

    def store_manifest(
        self, manifest: DecodeManifest, created_by: str, created_at: datetime
    ) -> None:
        _get(self._traces, manifest.inputs.trace_id)
        for key in manifest.inputs.keys:
            if _get(self._keys, key.key_id) != key:
                raise ConflictError(f"{key.key_id} has other data")
        _add(self._manifests, manifest.manifest_id, manifest)
        self._makers.setdefault(manifest.manifest_id, (created_by, created_at))

    def retrieve_manifest(self, manifest_id: str) -> DecodeManifest:
        return _get(self._manifests, manifest_id)

    def retrieve_trace_manifests(
        self, trace_id: str
    ) -> Sequence[CatalogedManifest]:
        found = [
            CatalogedManifest(
                manifest=self._manifests[key], created_by=by, created_at=at
            )
            for key, (by, at) in sorted(self._makers.items())
            if self._manifests[key].inputs.trace_id == trace_id
        ]
        return sorted(found, key=lambda item: item.created_at, reverse=True)

    def retrieve_instance_manifest(self, instance_id: str) -> DecodeManifest:
        instance = _get(self._instances, instance_id)
        detection = self._detections[instance.detection_rev]
        correlation = self._correlations[detection.inputs.correlation_rev]
        return self._manifests[correlation.inputs.manifest_id]

    def store_correlation(
        self, run: CorrelationRun, contexts: Sequence[UEContext]
    ) -> None:
        _get(self._manifests, run.inputs.manifest_id)
        _add(self._correlations, run.correlation_rev, run)
        for context in contexts:
            _add(self._contexts, context.ue_id, context)
        self._current_correlations[run.inputs.manifest_id] = run

    def retrieve_correlation(self, correlation_rev: str) -> CorrelationRun:
        return _get(self._correlations, correlation_rev)

    def retrieve_current_correlation(self, manifest_id: str) -> CorrelationRun:
        return _get(self._current_correlations, manifest_id)

    def store_detection(
        self,
        run: DetectionRun,
        instances: Sequence[ProcedureInstance],
        detected_at: datetime | None = None,
    ) -> None:
        correlation = _get(self._correlations, run.inputs.correlation_rev)
        for instance in instances:
            _get(self._contexts, instance.ue_id)
        _add(self._detections, run.detection_rev, run)
        for instance in instances:
            _add(self._instances, instance.instance_id, instance)
        self._detection_times.setdefault(run.detection_rev, detected_at)
        self._current_detections[correlation.inputs.manifest_id] = run

    def retrieve_detections(
        self, manifest_id: str
    ) -> Sequence[CatalogedDetection]:
        current = self._current_detections.get(manifest_id)
        found = [
            CatalogedDetection(
                run=run,
                detected_at=self._detection_times[key],
                is_current=run == current,
            )
            for key, run in sorted(self._detections.items())
            if self._correlations[run.inputs.correlation_rev].inputs.manifest_id
            == manifest_id
        ]
        return sorted(
            found,
            key=lambda item: (
                -item.detected_at.timestamp() if item.detected_at else 0.0
            ),
        )

    def retrieve_detection(self, detection_rev: str) -> DetectionRun:
        return _get(self._detections, detection_rev)

    def retrieve_current_detection(self, manifest_id: str) -> DetectionRun:
        return _get(self._current_detections, manifest_id)

    def retrieve_contexts(self, correlation_rev: str) -> Sequence[UEContext]:
        contexts = (
            context
            for context in self._contexts.values()
            if context.correlation_rev == correlation_rev
        )
        return sorted(contexts, key=lambda item: parse_run_counter(item.ue_id))

    def retrieve_instances(
        self, detection_rev: str
    ) -> Sequence[ProcedureInstance]:
        instances = (
            instance
            for instance in self._instances.values()
            if instance.detection_rev == detection_rev
        )
        return sorted(
            instances, key=lambda item: parse_run_counter(item.instance_id)
        )

    def retrieve_instance(self, instance_id: str) -> ProcedureInstance:
        return _get(self._instances, instance_id)

    def store_manual_instance(self, instance: ProcedureInstance) -> None:
        _get(self._detections, instance.detection_rev)
        _get(self._contexts, instance.ue_id)
        if instance.instance_id in self._instances:
            raise ConflictError(f"{instance.instance_id} is there already")
        self._instances[instance.instance_id] = instance

    def store_content_revision(self, revision: ContentRevision) -> None:
        known = self._contents.setdefault(revision.content_rev, revision)
        if known.variants != revision.variants:
            raise ConflictError(f"{revision.content_rev} has other data")

    def retrieve_content_revision(self, content_rev: str) -> ContentRevision:
        return _get(self._contents, content_rev)

    def store_bindings(self, bindings: Sequence[Binding]) -> None:
        changes = {}
        for binding in bindings:
            _get(self._instances, binding.instance_id)
            _get(self._contents, binding.content_rev)
            key = (binding.instance_id, binding.content_rev, binding.step_id)
            old = self._bindings.get(key)
            if old is not None and old.review_status in _CLOSED:
                status = {"review_status": binding.review_status}
                if old.model_copy(update=status) != binding:
                    raise ConflictError(f"{binding.step_id} is published")
            changes[key] = binding
        self._bindings |= changes

    def retrieve_bindings(
        self, instance_id: str, content_rev: str
    ) -> Sequence[Binding]:
        return [
            binding
            for key, binding in sorted(self._bindings.items())
            if key[:2] == (instance_id, content_rev)
        ]

    def retrieve_bound_keys(self, instance_id: str) -> Sequence[MessageKey]:
        _get(self._instances, instance_id)
        keys = {
            key
            for binding in self._bindings.values()
            if binding.instance_id == instance_id
            for key in binding.message_keys
        }
        return sorted(keys, key=parse_message_key)

    def store_review(
        self, review: BindingReview, replaces: BindingReview | None
    ) -> None:
        _get(self._instances, review.instance_id)
        _get(self._contents, review.content_rev)
        key = (review.instance_id, review.content_rev)
        if self._reviews.get(key) != replaces:
            raise ConflictError(f"the review of {key[0]} changed")
        self._reviews[key] = review

    def retrieve_review(
        self, instance_id: str, content_rev: str
    ) -> BindingReview:
        try:
            return self._reviews[instance_id, content_rev]
        except KeyError:
            raise NotFoundError(f"no review of {instance_id}") from None

    def retrieve_reviews(self, state: ReviewState) -> Sequence[BindingReview]:
        reviews = (
            item for item in self._reviews.values() if item.state is state
        )
        return sorted(
            reviews,
            key=lambda item: (
                item.submitted_at,
                item.instance_id,
                item.content_rev,
            ),
        )

    def store_pack(self, pack: CatalogedPack) -> None:
        _get(self._instances, pack.instance_id)
        _get(self._contents, pack.content_rev)
        manifest = _get(self._manifests, pack.manifest_id)
        if pack.supersedes is not None:
            _get(self._packs, pack.supersedes)
        known = self._packs.get(pack.pack_id, pack)
        _add(
            self._packs,
            pack.pack_id,
            pack.model_copy(update={"status": known.status}),
        )
        self._pack_traces[pack.pack_id] = manifest.inputs.trace_id

    def store_pack_status(self, pack_id: str, status: PackStatus) -> None:
        pack = _get(self._packs, pack_id)
        self._packs[pack_id] = pack.model_copy(update={"status": status})

    def retrieve_pack(self, pack_id: str) -> CatalogedPack:
        return _get(self._packs, pack_id)

    def retrieve_packs(self, trace_id: str) -> Sequence[CatalogedPack]:
        packs = (
            pack
            for pack in self._packs.values()
            if self._pack_traces[pack.pack_id] == trace_id
        )
        return sorted(packs, key=lambda item: parse_run_counter(item.pack_id))

    def retrieve_pack_trace(self, pack_id: str) -> str:
        self.retrieve_pack(pack_id)
        return self._pack_traces[pack_id]

    def purge_trace(
        self, trace_id: str, kept_packs: Sequence[CatalogedPack]
    ) -> None:
        self.store_trace_status(trace_id, TraceStatus.PURGED)
        for pack in self.retrieve_packs(trace_id):
            del self._packs[pack.pack_id]
        self._packs |= {pack.pack_id: pack for pack in kept_packs}
        for key in self.retrieve_trace_keys(trace_id):
            del self._keys[key.key_id]
        manifests = {
            key
            for key, manifest in self._manifests.items()
            if manifest.inputs.trace_id == trace_id
        }
        correlations = {
            key
            for key, run in self._correlations.items()
            if run.inputs.manifest_id in manifests
        }
        detections = {
            key
            for key, run in self._detections.items()
            if run.inputs.correlation_rev in correlations
        }
        instances = {
            key
            for key, instance in self._instances.items()
            if instance.detection_rev in detections
        }
        contexts = {
            key
            for key, context in self._contexts.items()
            if context.correlation_rev in correlations
        }
        jobs = {
            key
            for key, outcome in self._outcomes.items()
            if outcome.result == trace_id
        }
        rows: list[tuple[dict[Any, Any], Collection[object]]] = [
            (self._people, {trace_id}),
            (self._probes, {trace_id}),
            (self._topologies, {trace_id}),
            (self._manifests, manifests),
            (self._makers, manifests),
            (self._correlations, correlations),
            (self._current_correlations, manifests),
            (self._contexts, contexts),
            (self._detections, detections),
            (self._detection_times, detections),
            (self._current_detections, manifests),
            (self._instances, instances),
            (
                self._bindings,
                {key for key in self._bindings if key[0] in instances},
            ),
            (
                self._reviews,
                {key for key in self._reviews if key[0] in instances},
            ),
            (self._outcomes, jobs),
        ]
        for items, identifiers in rows:
            for identifier in identifiers:
                items.pop(identifier, None)

    def remove_job_outcome(self, job_id: JobId) -> None:
        self._outcomes.pop(job_id, None)

    def store_job_outcome(self, outcome: JobOutcome) -> None:
        self._outcomes[outcome.job_id] = outcome

    def retrieve_job_outcome(self, job_id: JobId) -> JobOutcome:
        try:
            return self._outcomes[job_id]
        except KeyError:
            raise NotFoundError(f"no outcome of job {job_id}") from None
