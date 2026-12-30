"""Audit log in PostgreSQL (SAD G.1.4)."""

from collections.abc import Iterator, Sequence
from typing import Final

from sqlalchemy import Connection, Engine, RowMapping, func, insert, select

from psim_adapters.postgres.database import begin_transaction
from psim_adapters.postgres.tables import audit_event
from psim_core.model.audit import (
    AuditAnchor,
    AuditEntry,
    AuditEvent,
    AuditQuery,
    format_audit_time,
)

# The number of this lock has no meaning. It is only for the audit log.
_CHAIN_LOCK: Final = 0x5053_494D_0001
_ROWS_IN_MEMORY: Final = 1000


class PostgresAuditEventsAdapter:
    """Adapter of ForStoringAuditEvents."""

    def __init__(self, engine: Engine) -> None:
        """Use an engine for a database that has all migrations."""
        self._engine = engine

    def store(self, entry: AuditEntry) -> AuditEvent:
        """Add one event at the end of the chain."""
        with begin_transaction(self._engine) as connection:
            # A lock of the table needs a right to change rows, and the
            # account of the API must not have it.
            connection.execute(select(func.pg_advisory_xact_lock(_CHAIN_LOCK)))
            event = AuditEvent.seal(entry, _read_last(connection))
            row = entry.model_dump() | {
                "event_id": event.seq,
                "prev_hash": event.prev_hash,
                "hash": event.hash,
            }
            connection.execute(insert(audit_event).values(row))
        return event

    def retrieve_newest(self, query: AuditQuery) -> Sequence[AuditEvent]:
        """Return the events that the query allows, the newest one first."""
        columns = audit_event.c
        wanted = query.model_dump(
            exclude={"before", "limit"}, exclude_none=True
        )
        statement = (
            select(audit_event)
            .where(*(columns[name] == value for name, value in wanted.items()))
            .order_by(columns.event_id.desc())
            .limit(query.limit)
        )
        if query.before is not None:
            statement = statement.where(columns.event_id < query.before)
        with begin_transaction(self._engine) as connection:
            rows = connection.execute(statement).mappings().all()
        return [_build_event(row) for row in rows]

    def retrieve_all(self) -> Iterator[AuditEvent]:
        """Give all events in the order of their numbers, one at a time."""
        query = select(audit_event).order_by(audit_event.c.event_id)
        with begin_transaction(self._engine) as connection:
            rows = connection.execution_options(
                yield_per=_ROWS_IN_MEMORY
            ).execute(query)
            for row in rows.mappings():
                yield _build_event(row)


def _read_last(connection: Connection) -> AuditAnchor | None:
    query = (
        select(audit_event.c.event_id, audit_event.c.hash)
        .order_by(audit_event.c.event_id.desc())
        .limit(1)
    )
    row = connection.execute(query).one_or_none()
    return None if row is None else AuditAnchor(seq=row.event_id, hash=row.hash)


def _build_event(row: RowMapping) -> AuditEvent:
    content = {name: value for name, value in row.items() if value is not None}
    prev_hash = content.pop("prev_hash", None)
    seq, own_hash = content.pop("event_id"), content.pop("hash")
    content["at"] = format_audit_time(content["at"])
    return AuditEvent(
        seq=seq, content=content, prev_hash=prev_hash, hash=own_hash
    )
