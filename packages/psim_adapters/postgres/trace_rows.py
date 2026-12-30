"""Delete the rows of a trace (SAD C.1.5, ADR-PSIM-064)."""

from collections.abc import Sequence

from sqlalchemy import Connection, delete, select, update

from psim_adapters.postgres import tables
from psim_core.model.catalog import CatalogedPack
from psim_core.model.vocabulary import TraceStatus


def delete_trace_rows(
    connection: Connection,
    trace_id: str,
    kept_packs: Sequence[CatalogedPack],
) -> None:
    """Delete all rows of a trace but its own and those of the kept packs.

    A new table with data of a trace needs a line here. The integration test
    of the deletion fails until it has one.
    """
    _delete_packs(connection, trace_id, kept_packs)
    manifests = select(tables.decode_manifest.c.manifest_id).where(
        tables.decode_manifest.c.trace_id == trace_id
    )
    correlations = select(tables.correlation_run.c.correlation_rev).where(
        tables.correlation_run.c.manifest_id.in_(manifests)
    )
    detections = select(tables.detection_run.c.detection_rev).where(
        tables.detection_run.c.manifest_id.in_(manifests)
    )
    contexts = select(tables.ue_context.c.ue_id).where(
        tables.ue_context.c.correlation_rev.in_(correlations)
    )
    instances = select(tables.procedure_instance.c.instance_id).where(
        tables.procedure_instance.c.detection_rev.in_(detections)
    )
    # Children before parents. The messages of a binding go with it.
    for column, parents in (
        (tables.annotation.c.instance_id, instances),
        (tables.binding_review.c.instance_id, instances),
        (tables.binding.c.instance_id, instances),
        (tables.procedure_instance.c.detection_rev, detections),
        (tables.ue_identifier.c.ue_id, contexts),
        (tables.ue_context.c.correlation_rev, correlations),
        (tables.detection_run.c.manifest_id, manifests),
        (tables.correlation_run.c.manifest_id, manifests),
        (tables.decode_manifest_key.c.manifest_id, manifests),
    ):
        connection.execute(delete(column.table).where(column.in_(parents)))
    for table in (
        tables.decode_manifest,
        tables.trace_person,
        tables.trace_probe,
        tables.trace_topology,
    ):
        connection.execute(delete(table).where(table.c.trace_id == trace_id))
    connection.execute(
        delete(tables.key_ref).where(
            tables.key_ref.c.scope["trace"].astext == trace_id
        )
    )
    # The result of S1 is the ID of the trace.
    outcome = tables.job_outcome
    connection.execute(delete(outcome).where(outcome.c.result == trace_id))
    connection.execute(
        update(tables.trace)
        .where(tables.trace.c.trace_id == trace_id)
        .values(status=TraceStatus.PURGED)
    )


def _delete_packs(
    connection: Connection, trace_id: str, kept_packs: Sequence[CatalogedPack]
) -> None:
    table = tables.evidence_pack
    # A pack that stays must not name one that goes.
    for pack in kept_packs:
        connection.execute(
            update(table)
            .where(table.c.pack_id == pack.pack_id)
            .values(supersedes=pack.supersedes)
        )
    connection.execute(
        delete(table).where(
            table.c.trace_id == trace_id,
            table.c.pack_id.not_in([pack.pack_id for pack in kept_packs]),
        )
    )
