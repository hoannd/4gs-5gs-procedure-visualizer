"""Rows of the catalog: how an entity goes into the tables and comes back."""

from collections import defaultdict
from collections.abc import Iterable, Sequence
from typing import Any, Final

from sqlalchemy import (
    Column,
    ColumnElement,
    Connection,
    RowMapping,
    Table,
    delete,
    select,
    update,
)
from sqlalchemy.dialects.postgresql import insert

from psim_adapters.postgres import tables
from psim_core.model import (
    Binding,
    ContentRevision,
    KeyReference,
    ProcedureInstance,
    Trace,
    UEContext,
)
from psim_core.model.catalog import CatalogedPack
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.identifiers import parse_run_counter
from psim_core.model.review import BindingReview
from psim_core.model.vocabulary import InstanceOrigin, ReviewStatus

_CLOSED: Final = frozenset({ReviewStatus.PUBLISHED, ReviewStatus.SUPERSEDED})


def insert_rows(
    connection: Connection, table: Table, rows: Sequence[dict[str, Any]]
) -> bool:
    """Insert rows. Return False when a row with the same key is there."""
    if not rows:
        return True
    statement = (
        insert(table).on_conflict_do_nothing().returning(_get_key(table))
    )
    return len(connection.execute(statement, rows).all()) == len(rows)


def read_row(connection: Connection, table: Table, key: str) -> RowMapping:
    """Return the row with this key.

    Raises:
        NotFoundError: The table has no such row.
    """
    query = select(table).where(_get_key(table) == key)
    row = connection.execute(query).mappings().one_or_none()
    if row is None:
        raise NotFoundError(f"the catalog has no {table.name} {key}")
    return row


def lock_row(connection: Connection, table: Table, key: str) -> None:
    """Keep other writers away from a row until the transaction ends.

    Raises:
        NotFoundError: The table has no such row.
    """
    column = _get_key(table)
    query = select(column).where(column == key).with_for_update()
    if connection.scalar(query) is None:
        raise NotFoundError(f"the catalog has no {table.name} {key}")


def make_current(
    connection: Connection, table: Table, manifest_id: str, revision: str
) -> None:
    """Move the mark "current" of a manifest to one run."""
    # Two statements, because the index allows one current run at any time.
    connection.execute(
        update(table)
        .where(table.c.manifest_id == manifest_id, table.c.is_current)
        .values(is_current=False)
    )
    connection.execute(
        update(table).where(_get_key(table) == revision).values(is_current=True)
    )


def check_equal(identifier: str, known: object, new: object) -> None:
    """Refuse other data under an identifier that the catalog has.

    Raises:
        ConflictError: The two values are different.
    """
    if known != new:
        raise ConflictError(f"the catalog has other data for {identifier}")


def check_run(revision: str, revisions: Sequence[str]) -> None:
    """Refuse entities of another run.

    Raises:
        InputDataError: One of the revisions is different.
    """
    if any(item != revision for item in revisions):
        raise InputDataError(f"an entity does not belong to {revision}")


def read_trace(connection: Connection, trace_id: str) -> Trace:
    """Return one trace."""
    return Trace.from_document(
        dict(read_row(connection, tables.trace, trace_id))
    )


def read_key(connection: Connection, key_id: str) -> KeyReference:
    """Return the kind and the scope of one key."""
    return KeyReference.from_document(
        dict(read_row(connection, tables.key_ref, key_id))
    )


def read_content(connection: Connection, content_rev: str) -> ContentRevision:
    """Return one build of the content."""
    row = read_row(connection, tables.content_revision, content_rev)
    return ContentRevision.from_document(
        dict(row) | {"built_at": row["built_at"].isoformat()}
    )


def insert_contexts(
    connection: Connection, contexts: Sequence[UEContext]
) -> None:
    """Add the UE Contexts of a new correlation and their identifiers."""
    rows = [
        context.model_dump(mode="json", exclude={"identifiers"})
        for context in contexts
    ]
    _insert_new(connection, tables.ue_context, rows)
    identifiers = [
        {"ue_id": context.ue_id, "position": position}
        | identifier.model_dump(mode="json")
        for context in contexts
        for position, identifier in enumerate(context.identifiers)
    ]
    _insert_new(connection, tables.ue_identifier, identifiers)


def sort_contexts(contexts: Sequence[UEContext]) -> list[UEContext]:
    """Return the contexts in the order of their numbers."""
    return sorted(contexts, key=lambda item: parse_run_counter(item.ue_id))


def read_contexts(
    connection: Connection, correlation_rev: str
) -> list[UEContext]:
    """Return the UE Contexts of a correlation in the order of their IDs."""
    contexts, identifiers = tables.ue_context, tables.ue_identifier
    is_in_run = contexts.c.correlation_rev == correlation_rev
    query = (
        select(identifiers)
        .join(contexts)
        .where(is_in_run)
        .order_by(identifiers.c.ue_id, identifiers.c.position)
    )
    groups: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in connection.execute(query).mappings():
        values = dict(row)
        del values["position"]
        groups[values.pop("ue_id")].append(values)
    rows = connection.execute(select(contexts).where(is_in_run)).mappings()
    return sort_contexts(
        [
            UEContext.from_document(
                dict(row) | {"identifiers": groups[row["ue_id"]]}
            )
            for row in rows
        ]
    )


def insert_instances(
    connection: Connection, instances: Sequence[ProcedureInstance]
) -> None:
    """Add the instances of a new detection."""
    rows = []
    for instance in instances:
        row = instance.model_dump(mode="json")
        parts = row.pop("confidence")
        row["confidence"] = parts.pop("score")
        row["confidence_parts"] = parts
        rows.append(row)
    ue_ids = {instance.ue_id for instance in instances}
    for ue_id in sorted(ue_ids):
        read_row(connection, tables.ue_context, ue_id)
    _insert_new(connection, tables.procedure_instance, rows)


def sort_instances(
    instances: Sequence[ProcedureInstance],
) -> list[ProcedureInstance]:
    """Return the instances in the order of their numbers."""
    return sorted(
        instances, key=lambda item: parse_run_counter(item.instance_id)
    )


def select_detected(
    instances: Iterable[ProcedureInstance],
) -> list[ProcedureInstance]:
    """Return the instances that S6 found, without those that people made."""
    return [
        item for item in instances if item.origin is InstanceOrigin.DETECTED
    ]


def read_instances(
    connection: Connection, detection_rev: str
) -> list[ProcedureInstance]:
    """Return the instances of a detection in the order of their IDs."""
    table = tables.procedure_instance
    query = select(table).where(table.c.detection_rev == detection_rev)
    rows = connection.execute(query).mappings()
    return sort_instances([_build_instance(row) for row in rows])


def read_instance(
    connection: Connection, instance_id: str
) -> ProcedureInstance:
    """Return one Procedure Instance."""
    return _build_instance(
        read_row(connection, tables.procedure_instance, instance_id)
    )


def _build_instance(row: RowMapping) -> ProcedureInstance:
    values = dict(row)
    values["confidence"] = {
        "score": values["confidence"],
        **values.pop("confidence_parts"),
    }
    return ProcedureInstance.from_document(values)


def read_pack(row: RowMapping) -> CatalogedPack:
    """Return the pack of a row."""
    document = dict(row) | {"approved_at": row["approved_at"].isoformat()}
    # The trace is behind the manifest, so the entity does not repeat it.
    del document["trace_id"]
    return CatalogedPack.from_document(document)


def store_binding(connection: Connection, binding: Binding) -> None:
    """Add a binding, or replace the older one of the same step.

    Raises:
        ConflictError: The older one is published, and more than its review
            status is different.
    """
    messages = tables.binding_message
    known = _read_bindings(
        connection,
        *_select_binding(tables.binding, binding),
        messages_filter=_select_binding(messages, binding),
    )
    if known and known[0].review_status in _CLOSED:
        status = {"review_status": binding.review_status}
        check_equal(
            binding.step_id, known[0].model_copy(update=status), binding
        )
    row = binding.model_dump(mode="json", exclude={"message_keys"})
    statement = insert(tables.binding).values(row)
    connection.execute(
        statement.on_conflict_do_update(
            index_elements=list(tables.binding.primary_key), set_=row
        )
    )
    key = {
        column.name: row[column.name] for column in tables.binding.primary_key
    }
    connection.execute(
        delete(messages).where(*_select_binding(messages, binding))
    )
    rows = [
        key | {"message_key": message_key, "position": position}
        for position, message_key in enumerate(binding.message_keys)
    ]
    _insert_new(connection, messages, rows)


def read_bindings(
    connection: Connection, instance_id: str, content_rev: str
) -> list[Binding]:
    """Return the bindings of an instance in the order of the steps."""
    table, messages = tables.binding, tables.binding_message
    return _read_bindings(
        connection,
        table.c.instance_id == instance_id,
        table.c.content_rev == content_rev,
        messages_filter=(
            messages.c.instance_id == instance_id,
            messages.c.content_rev == content_rev,
        ),
    )


def read_review(
    connection: Connection, instance_id: str, content_rev: str
) -> BindingReview | None:
    """Return the review of a binding set, or None."""
    table = tables.binding_review
    query = select(table).where(
        table.c.instance_id == instance_id, table.c.content_rev == content_rev
    )
    row = connection.execute(query).mappings().one_or_none()
    return None if row is None else build_review(row)


def build_review(row: RowMapping) -> BindingReview:
    """Return the review of a row."""
    return BindingReview.model_validate(dict(row), strict=False)


def _read_bindings(
    connection: Connection,
    *bindings_filter: ColumnElement[bool],
    messages_filter: Sequence[ColumnElement[bool]],
) -> list[Binding]:
    table, messages = tables.binding, tables.binding_message
    keys: defaultdict[str, list[str]] = defaultdict(list)
    query = (
        select(messages.c.step_id, messages.c.message_key)
        .where(*messages_filter)
        .order_by(messages.c.step_id, messages.c.position)
    )
    for step_id, message_key in connection.execute(query):
        keys[step_id].append(message_key)
    rows = connection.execute(select(table).where(*bindings_filter)).mappings()
    # Sorted here, because the order of texts in a database depends on its
    # locale.
    return sorted(
        (
            Binding.from_document(
                dict(row) | {"message_keys": keys[row["step_id"]]}
            )
            for row in rows
        ),
        key=lambda item: item.step_id,
    )


def _select_binding(
    table: Table, binding: Binding
) -> tuple[ColumnElement[bool], ...]:
    return (
        table.c.instance_id == binding.instance_id,
        table.c.step_id == binding.step_id,
        table.c.content_rev == binding.content_rev,
    )


def _insert_new(
    connection: Connection, table: Table, rows: Sequence[dict[str, Any]]
) -> None:
    if not insert_rows(connection, table, rows):
        raise ConflictError(f"{table.name} already has one of the rows")


def _get_key(table: Table) -> Column[Any]:
    return next(iter(table.primary_key))
