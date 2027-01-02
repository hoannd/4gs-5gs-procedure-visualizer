"""Catalog in PostgreSQL (SAD B5-7)."""

from collections.abc import Sequence
from contextlib import AbstractContextManager
from datetime import datetime
from typing import cast

from sqlalchemy import Connection, Engine, delete, select, update
from sqlalchemy.dialects.postgresql import insert

from psim_adapters.postgres import tables
from psim_adapters.postgres.catalog_rows import (
    build_review,
    check_equal,
    check_run,
    insert_contexts,
    insert_instances,
    insert_rows,
    lock_row,
    make_current,
    read_bindings,
    read_content,
    read_contexts,
    read_instance,
    read_instances,
    read_key,
    read_pack,
    read_review,
    read_row,
    read_trace,
    select_detected,
    sort_contexts,
    sort_instances,
    store_binding,
)
from psim_adapters.postgres.database import begin_transaction
from psim_adapters.postgres.trace_rows import delete_trace_rows
from psim_core.model import (
    Binding,
    ContentRevision,
    CorrelationRun,
    DecodeManifest,
    DetectionRun,
    KeyReference,
    MessageKey,
    ProcedureInstance,
    TopologyMap,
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
from psim_core.model.jobs import JobError, JobId, JobOutcome
from psim_core.model.review import BindingReview
from psim_core.model.trace_reports import ProbeReference
from psim_core.model.vocabulary import PackStatus, ReviewState, TraceStatus


class PostgresCatalogEntriesAdapter:
    """Adapter of ForStoringCatalogEntries. Each method is a transaction."""

    def __init__(self, engine: Engine) -> None:
        """Use an engine for a database that has all migrations."""
        self._engine = engine

    def store_trace(self, trace: Trace) -> None:
        """Add a trace. The status of a trace that is there stays."""
        with self._begin() as connection:
            row = trace.model_dump(mode="json")
            if insert_rows(connection, tables.trace, [row]):
                return
            known = read_trace(connection, trace.trace_id)
            check_equal(
                trace.trace_id,
                known,
                trace.model_copy(update={"status": known.status}),
            )

    def store_trace_status(self, trace_id: str, status: TraceStatus) -> None:
        """Change the status of a trace."""
        with self._begin() as connection:
            result = connection.execute(
                update(tables.trace)
                .where(tables.trace.c.trace_id == trace_id)
                .values(status=status)
            )
            if result.rowcount == 0:
                raise NotFoundError(f"the catalog has no trace {trace_id}")

    def retrieve_trace(self, trace_id: str) -> Trace:
        """Return one trace."""
        with self._begin() as connection:
            return read_trace(connection, trace_id)

    def retrieve_traces(self) -> Sequence[Trace]:
        """Return all traces in the order of their IDs."""
        query = select(tables.trace).order_by(tables.trace.c.trace_id)
        with self._begin() as connection:
            rows = connection.execute(query).mappings().all()
        return [Trace.from_document(dict(row)) for row in rows]

    def store_trace_person(self, trace_id: str, person: TracePerson) -> None:
        """Put a person on the list of a trace."""
        with self._begin() as connection:
            read_row(connection, tables.trace, trace_id)
            row = person.model_dump() | {"trace_id": trace_id}
            connection.execute(
                insert(tables.trace_person).values(row).on_conflict_do_nothing()
            )

    def retrieve_trace_people(self, trace_id: str) -> Sequence[TracePerson]:
        """Return the people of a trace, the first one first."""
        table = tables.trace_person
        query = (
            select(table.c.subject, table.c.name, table.c.role, table.c.since)
            .where(table.c.trace_id == trace_id)
            .order_by(table.c.since, table.c.subject, table.c.role)
        )
        with self._begin() as connection:
            rows = connection.execute(query).mappings().all()
        return [
            TracePerson.model_validate(dict(row), strict=False) for row in rows
        ]

    def store_probe_reference(
        self, trace_id: str, reference: ProbeReference
    ) -> None:
        """Keep which files S2 wrote. It replaces an older reference."""
        values = reference.model_dump()
        statement = (
            insert(tables.trace_probe)
            .values(trace_id=trace_id, **values)
            .on_conflict_do_update(index_elements=["trace_id"], set_=values)
        )
        with self._begin() as connection:
            read_row(connection, tables.trace, trace_id)
            connection.execute(statement)

    def retrieve_probe_reference(self, trace_id: str) -> ProbeReference:
        """Return which files S2 wrote last for a trace."""
        with self._begin() as connection:
            row = read_row(connection, tables.trace_probe, trace_id)
        return ProbeReference(
            probe_key=row["probe_key"], draft_key=row["draft_key"]
        )

    def store_topology(self, saved: SavedTopology) -> None:
        """Keep the edited Topology Map. It replaces that of its trace."""
        trace_id = saved.topology.trace
        values = {
            "document": saved.topology.model_dump(mode="json"),
            "saved_by": saved.saved_by,
            "saved_at": saved.saved_at,
        }
        statement = (
            insert(tables.trace_topology)
            .values(trace_id=trace_id, **values)
            .on_conflict_do_update(index_elements=["trace_id"], set_=values)
        )
        with self._begin() as connection:
            read_row(connection, tables.trace, trace_id)
            connection.execute(statement)

    def retrieve_topology(self, trace_id: str) -> SavedTopology:
        """Return the Topology Map that a person saved last for a trace."""
        with self._begin() as connection:
            row = read_row(connection, tables.trace_topology, trace_id)
        return SavedTopology(
            topology=TopologyMap.from_document(row["document"]),
            saved_by=row["saved_by"],
            saved_at=row["saved_at"],
        )

    def store_key_reference(self, key: KeyReference) -> None:
        """Add the kind and the scope of a key, never its value."""
        with self._begin() as connection:
            row = key.model_dump(mode="json")
            if not insert_rows(connection, tables.key_ref, [row]):
                check_equal(key.key_id, read_key(connection, key.key_id), key)

    def retrieve_key_reference(self, key_id: str) -> KeyReference:
        """Return the kind and the scope of one key."""
        with self._begin() as connection:
            return read_key(connection, key_id)

    def retrieve_trace_keys(self, trace_id: str) -> Sequence[KeyReference]:
        """Return the keys that belong to this trace only, by their IDs."""
        table = tables.key_ref
        query = (
            select(table)
            .where(table.c.scope["trace"].astext == trace_id)
            .order_by(table.c.key_id)
        )
        with self._begin() as connection:
            rows = connection.execute(query).mappings().all()
        return [KeyReference.from_document(dict(row)) for row in rows]

    def store_manifest(
        self, manifest: DecodeManifest, created_by: str, created_at: datetime
    ) -> None:
        """Add a Decode Manifest and its links to the keys."""
        manifest_id = manifest.manifest_id
        with self._begin() as connection:
            read_row(connection, tables.trace, manifest.inputs.trace_id)
            for key in manifest.inputs.keys:
                check_equal(key.key_id, read_key(connection, key.key_id), key)
            row = {
                "manifest_id": manifest_id,
                "trace_id": manifest.inputs.trace_id,
                "document": manifest.model_dump(mode="json"),
                "created_by": created_by,
                "created_at": created_at,
            }
            if not insert_rows(connection, tables.decode_manifest, [row]):
                # The ID is the hash of the inputs, so the inputs are equal.
                return
            key_ids = {key.key_id for key in manifest.inputs.keys}
            insert_rows(
                connection,
                tables.decode_manifest_key,
                [
                    {"manifest_id": manifest_id, "key_id": key_id}
                    for key_id in sorted(key_ids)
                ],
            )

    def retrieve_manifest(self, manifest_id: str) -> DecodeManifest:
        """Return one Decode Manifest."""
        with self._begin() as connection:
            row = read_row(connection, tables.decode_manifest, manifest_id)
        return DecodeManifest.from_document(row["document"])

    def retrieve_trace_manifests(
        self, trace_id: str
    ) -> Sequence[CatalogedManifest]:
        """Return the manifests of a trace, the newest one first."""
        table = tables.decode_manifest
        query = (
            select(table.c.document, table.c.created_by, table.c.created_at)
            .where(table.c.trace_id == trace_id)
            .order_by(table.c.created_at.desc(), table.c.manifest_id)
        )
        with self._begin() as connection:
            rows = connection.execute(query).mappings().all()
        return [
            CatalogedManifest(
                manifest=DecodeManifest.from_document(row["document"]),
                created_by=row["created_by"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    def retrieve_instance_manifest(self, instance_id: str) -> DecodeManifest:
        """Return the Decode Manifest behind a Procedure Instance."""
        query = (
            select(tables.decode_manifest.c.document)
            .join(
                tables.detection_run,
                tables.detection_run.c.manifest_id
                == tables.decode_manifest.c.manifest_id,
            )
            .join(tables.procedure_instance)
            .where(tables.procedure_instance.c.instance_id == instance_id)
        )
        with self._begin() as connection:
            document = connection.scalar(query)
        if document is None:
            raise NotFoundError(f"the catalog has no instance {instance_id}")
        return DecodeManifest.from_document(document)

    def store_correlation(
        self, run: CorrelationRun, contexts: Sequence[UEContext]
    ) -> None:
        """Add a correlation and make it the current one of its manifest."""
        revision = run.correlation_rev
        manifest_id = run.inputs.manifest_id
        check_run(revision, [item.correlation_rev for item in contexts])
        with self._begin() as connection:
            lock_row(connection, tables.decode_manifest, manifest_id)
            row = {
                "correlation_rev": revision,
                "manifest_id": manifest_id,
                "link_rules_rev": run.inputs.link_rules_rev,
                "document": run.model_dump(mode="json"),
                "is_current": False,
            }
            if insert_rows(connection, tables.correlation_run, [row]):
                insert_contexts(connection, contexts)
            else:
                known = read_row(connection, tables.correlation_run, revision)
                check_equal(
                    revision,
                    CorrelationRun.from_document(known["document"]),
                    run,
                )
                check_equal(
                    revision,
                    read_contexts(connection, revision),
                    sort_contexts(contexts),
                )
            make_current(
                connection, tables.correlation_run, manifest_id, revision
            )

    def retrieve_correlation(self, correlation_rev: str) -> CorrelationRun:
        """Return one correlation."""
        with self._begin() as connection:
            row = read_row(connection, tables.correlation_run, correlation_rev)
        return CorrelationRun.from_document(row["document"])

    def retrieve_current_correlation(self, manifest_id: str) -> CorrelationRun:
        """Return the correlation whose UEs the Studio lists."""
        table = tables.correlation_run
        query = select(table.c.document).where(
            table.c.manifest_id == manifest_id, table.c.is_current
        )
        with self._begin() as connection:
            document = connection.scalar(query)
        if document is None:
            raise NotFoundError(f"{manifest_id} has no current correlation")
        return CorrelationRun.from_document(document)

    def store_detection(
        self,
        run: DetectionRun,
        instances: Sequence[ProcedureInstance],
        detected_at: datetime | None = None,
    ) -> None:
        """Add a detection and make it the current one of its manifest."""
        revision = run.detection_rev
        check_run(revision, [item.detection_rev for item in instances])
        with self._begin() as connection:
            correlation = read_row(
                connection, tables.correlation_run, run.inputs.correlation_rev
            )
            manifest_id = correlation["manifest_id"]
            lock_row(connection, tables.decode_manifest, manifest_id)
            row = {
                "detection_rev": revision,
                "correlation_rev": run.inputs.correlation_rev,
                "manifest_id": manifest_id,
                "signature_rev": run.inputs.signature_rev,
                "instance_count": run.quality.instances,
                "detected_at": detected_at,
                "document": run.model_dump(mode="json"),
                "is_current": False,
            }
            if insert_rows(connection, tables.detection_run, [row]):
                insert_instances(connection, instances)
            else:
                known = read_row(connection, tables.detection_run, revision)
                check_equal(
                    revision, known["document"], run.model_dump(mode="json")
                )
                # S6 does not find what a person added after its first run.
                check_equal(
                    revision,
                    select_detected(read_instances(connection, revision)),
                    select_detected(sort_instances(instances)),
                )
            make_current(
                connection, tables.detection_run, manifest_id, revision
            )

    def retrieve_detection(self, detection_rev: str) -> DetectionRun:
        """Return one detection."""
        with self._begin() as connection:
            row = read_row(connection, tables.detection_run, detection_rev)
        return DetectionRun.from_document(row["document"])

    def retrieve_current_detection(self, manifest_id: str) -> DetectionRun:
        """Return the detection whose instances the Studio lists."""
        table = tables.detection_run
        query = select(table.c.document).where(
            table.c.manifest_id == manifest_id, table.c.is_current
        )
        with self._begin() as connection:
            document = connection.scalar(query)
        if document is None:
            raise NotFoundError(f"{manifest_id} has no current detection")
        return DetectionRun.from_document(document)

    def retrieve_detections(
        self, manifest_id: str
    ) -> Sequence[CatalogedDetection]:
        """Return the detections of a manifest, the newest one first."""
        table = tables.detection_run
        query = (
            select(table.c.document, table.c.detected_at, table.c.is_current)
            .where(table.c.manifest_id == manifest_id)
            .order_by(
                table.c.detected_at.desc().nulls_last(), table.c.detection_rev
            )
        )
        with self._begin() as connection:
            rows = connection.execute(query).mappings().all()
        return [
            CatalogedDetection(
                run=DetectionRun.from_document(row["document"]),
                detected_at=row["detected_at"],
                is_current=row["is_current"],
            )
            for row in rows
        ]

    def retrieve_contexts(self, correlation_rev: str) -> Sequence[UEContext]:
        """Return the UE Contexts of a correlation in the order of their IDs."""
        with self._begin() as connection:
            return read_contexts(connection, correlation_rev)

    def retrieve_instances(
        self, detection_rev: str
    ) -> Sequence[ProcedureInstance]:
        """Return the instances of a detection in the order of their IDs."""
        with self._begin() as connection:
            return read_instances(connection, detection_rev)

    def retrieve_instance(self, instance_id: str) -> ProcedureInstance:
        """Return one Procedure Instance."""
        with self._begin() as connection:
            return read_instance(connection, instance_id)

    def store_manual_instance(self, instance: ProcedureInstance) -> None:
        """Add an instance that a person made to a detection."""
        table = tables.procedure_instance
        query = select(table.c.instance_id).where(
            table.c.instance_id == instance.instance_id
        )
        with self._begin() as connection:
            # Two people who take the same number wait for each other here.
            lock_row(connection, tables.detection_run, instance.detection_rev)
            if connection.scalar(query) is not None:
                raise ConflictError(
                    f"somebody else made {instance.instance_id} a moment ago"
                )
            insert_instances(connection, [instance])

    def store_content_revision(self, revision: ContentRevision) -> None:
        """Add a build of the content."""
        with self._begin() as connection:
            row = revision.model_dump()
            if not insert_rows(connection, tables.content_revision, [row]):
                known = read_content(connection, revision.content_rev)
                # Two jobs that add one build at once read different clocks.
                check_equal(
                    revision.content_rev, known.variants, revision.variants
                )

    def retrieve_content_revision(self, content_rev: str) -> ContentRevision:
        """Return one build of the content."""
        with self._begin() as connection:
            return read_content(connection, content_rev)

    def store_bindings(self, bindings: Sequence[Binding]) -> None:
        """Add bindings. A draft replaces the older draft of its step."""
        with self._begin() as connection:
            # The order of the locks is fixed, so two jobs cannot block.
            for instance_id in sorted({item.instance_id for item in bindings}):
                lock_row(connection, tables.procedure_instance, instance_id)
            for content_rev in {item.content_rev for item in bindings}:
                read_row(connection, tables.content_revision, content_rev)
            for binding in bindings:
                store_binding(connection, binding)

    def retrieve_bindings(
        self, instance_id: str, content_rev: str
    ) -> Sequence[Binding]:
        """Return the bindings of an instance in the order of the steps."""
        with self._begin() as connection:
            return read_bindings(connection, instance_id, content_rev)

    def retrieve_bound_keys(self, instance_id: str) -> Sequence[MessageKey]:
        """Return each message key of the bindings once, in trace order."""
        table = tables.binding_message
        query = (
            select(table.c.message_key)
            .where(table.c.instance_id == instance_id)
            .distinct()
        )
        with self._begin() as connection:
            read_row(connection, tables.procedure_instance, instance_id)
            keys = connection.scalars(query).all()
        return sorted(keys, key=parse_message_key)

    def store_review(
        self, review: BindingReview, replaces: BindingReview | None
    ) -> None:
        """Change the review of a binding set."""
        table = tables.binding_review
        values = review.model_dump() | {
            "confirmed_steps": list(review.confirmed_steps)
        }
        statement = (
            insert(table)
            .values(values)
            .on_conflict_do_update(
                index_elements=["instance_id", "content_rev"], set_=values
            )
        )
        with self._begin() as connection:
            # The lock makes the comparison and the change one step.
            lock_row(connection, tables.procedure_instance, review.instance_id)
            read_row(connection, tables.content_revision, review.content_rev)
            known = read_review(
                connection, review.instance_id, review.content_rev
            )
            if known != replaces:
                raise ConflictError(
                    f"somebody else changed the review of {review.instance_id}"
                )
            connection.execute(statement)

    def retrieve_review(
        self, instance_id: str, content_rev: str
    ) -> BindingReview:
        """Return the review of the bindings of an instance."""
        with self._begin() as connection:
            review = read_review(connection, instance_id, content_rev)
        if review is None:
            raise NotFoundError(f"the catalog has no review of {instance_id}")
        return review

    def retrieve_reviews(self, state: ReviewState) -> Sequence[BindingReview]:
        """Return the reviews in a state, the one that waits longest first."""
        table = tables.binding_review
        query = (
            select(table)
            .where(table.c.state == state)
            .order_by(
                table.c.submitted_at, table.c.instance_id, table.c.content_rev
            )
        )
        with self._begin() as connection:
            rows = connection.execute(query).mappings().all()
        return [build_review(row) for row in rows]

    def store_pack(self, pack: CatalogedPack) -> None:
        """Add an Evidence Pack. The status of a pack that is there stays."""
        with self._begin() as connection:
            parents = [
                (tables.procedure_instance, pack.instance_id),
                (tables.content_revision, pack.content_rev),
            ]
            if pack.supersedes is not None:
                parents.append((tables.evidence_pack, pack.supersedes))
            for table, key in parents:
                read_row(connection, table, key)
            manifest = read_row(
                connection, tables.decode_manifest, pack.manifest_id
            )
            row = pack.model_dump() | {"trace_id": manifest["trace_id"]}
            if insert_rows(connection, tables.evidence_pack, [row]):
                return
            known = read_pack(
                read_row(connection, tables.evidence_pack, pack.pack_id)
            )
            check_equal(
                pack.pack_id,
                known,
                pack.model_copy(update={"status": known.status}),
            )

    def store_pack_status(self, pack_id: str, status: PackStatus) -> None:
        """Change the status of a pack."""
        table = tables.evidence_pack
        with self._begin() as connection:
            result = connection.execute(
                update(table)
                .where(table.c.pack_id == pack_id)
                .values(status=status)
            )
            if result.rowcount == 0:
                raise NotFoundError(f"the catalog has no pack {pack_id}")

    def retrieve_pack(self, pack_id: str) -> CatalogedPack:
        """Return one Evidence Pack."""
        with self._begin() as connection:
            return read_pack(
                read_row(connection, tables.evidence_pack, pack_id)
            )

    def retrieve_packs(self, trace_id: str) -> Sequence[CatalogedPack]:
        """Return the packs of a trace in the order of their numbers."""
        table = tables.evidence_pack
        query = select(table).where(table.c.trace_id == trace_id)
        with self._begin() as connection:
            packs = [
                read_pack(row) for row in connection.execute(query).mappings()
            ]
        return sorted(packs, key=lambda item: parse_run_counter(item.pack_id))

    def retrieve_pack_trace(self, pack_id: str) -> str:
        """Return the trace of a pack, also when the trace is purged."""
        with self._begin() as connection:
            row = read_row(connection, tables.evidence_pack, pack_id)
        return cast("str", row["trace_id"])

    def purge_trace(
        self, trace_id: str, kept_packs: Sequence[CatalogedPack]
    ) -> None:
        """Delete the rows of a trace in one step, and set it to `purged`."""
        with self._begin() as connection:
            lock_row(connection, tables.trace, trace_id)
            delete_trace_rows(connection, trace_id, kept_packs)

    def remove_job_outcome(self, job_id: JobId) -> None:
        """Delete the outcome of a job. A missing one is not an error."""
        table = tables.job_outcome
        with self._begin() as connection:
            connection.execute(delete(table).where(table.c.job_id == job_id))

    def store_job_outcome(self, outcome: JobOutcome) -> None:
        """Keep the outcome of a job. It replaces that of an older run."""
        error = outcome.error
        values = {
            "result": outcome.result,
            "next_job_id": outcome.next_job_id,
            "error_code": error and error.code,
            "error_detail": error and error.detail,
        }
        statement = (
            insert(tables.job_outcome)
            .values(job_id=outcome.job_id, **values)
            .on_conflict_do_update(index_elements=["job_id"], set_=values)
        )
        with self._begin() as connection:
            connection.execute(statement)

    def retrieve_job_outcome(self, job_id: JobId) -> JobOutcome:
        """Return the outcome of the last run of a job."""
        table = tables.job_outcome
        query = select(table).where(table.c.job_id == job_id)
        with self._begin() as connection:
            row = connection.execute(query).mappings().one_or_none()
        if row is None:
            raise NotFoundError(f"the catalog has no outcome of job {job_id}")
        return JobOutcome(
            job_id=job_id,
            result=row["result"],
            next_job_id=row["next_job_id"],
            error=None
            if row["error_code"] is None
            else JobError(code=row["error_code"], detail=row["error_detail"]),
        )

    def _begin(self) -> AbstractContextManager[Connection]:
        return begin_transaction(self._engine)
