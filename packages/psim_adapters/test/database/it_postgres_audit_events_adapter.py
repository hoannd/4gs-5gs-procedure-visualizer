from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import DBAPIError

from psim_adapters.postgres.database import build_engine
from psim_adapters.postgres.postgres_audit_events_adapter import (
    PostgresAuditEventsAdapter,
)
from psim_adapters.postgres.tables import audit_event
from psim_adapters.test.database.temporary_database import allow_audit_changes
from psim_core.access.audit_chain import (
    BreakKind,
    ChainBreak,
    check_chain,
)
from psim_core.model.audit import AuditAnchor, AuditQuery
from psim_core.model.errors import TemporaryError
from psim_core.model.vocabulary import AuditObjectKind, AuditResult
from psim_core.test.audit_samples import ENTRY, build_entry

pytestmark = pytest.mark.integration

COUNT = 5
# Another value of the same length for each column, where one byte differs.
CHANGES = {
    "at": "at + interval '1 microsecond'",
    "actor": "'custodian02'",
    "actor_role": "'trace_custodiam'",
    "actor_method": "'cli'",
    "action": "'upload_tracf'",
    "object_kind": "'tracf'",
    "object_id": "overlay(object_id placing 'x' from 9)",
    "result": "'error'",
    "reason": "overlay(reason placing 'T' from 1)",
    "origin_address": "'192.0.2.8'",
    "session_id": "NULL",
    "details": """'{"files": 3, "lab": true}'""",
    "prev_hash": "translate(prev_hash, '0123456789', '1234567890')",
    "hash": "translate(hash, '0123456789', '1234567890')",
}


@pytest.fixture
def events(engine: Engine) -> PostgresAuditEventsAdapter:
    return PostgresAuditEventsAdapter(engine)


def _store(events: PostgresAuditEventsAdapter) -> None:
    for number in range(COUNT):
        events.store(build_entry(session_id=f"s-{number}"))


def _attack(engine: Engine, statement: str) -> None:
    with engine.begin() as connection:
        allow_audit_changes(connection)
        connection.execute(text(statement))


def _run(engine: Engine, statement: str) -> None:
    with engine.begin() as connection:
        for part in statement.split("; "):
            connection.execute(text(part))


def _list_breaks(events: PostgresAuditEventsAdapter) -> list[ChainBreak]:
    return list(check_chain(events.retrieve_all()).breaks)


def test_given_events_when_read_then_same_events_in_order(
    events: PostgresAuditEventsAdapter,
) -> None:
    empty = build_entry(
        actor_role=None,
        reason=None,
        origin_address=None,
        session_id=None,
        details={},
    )
    stored = [events.store(entry) for entry in (ENTRY, empty)]

    assert list(events.retrieve_all()) == stored
    assert [event.seq for event in stored] == [1, 2]
    assert check_chain(stored).last == AuditAnchor(seq=2, hash=stored[1].hash)


def test_given_parallel_writers_when_stored_then_one_chain(
    events: PostgresAuditEventsAdapter,
) -> None:
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(events.store, [ENTRY] * 40))

    report = check_chain(events.retrieve_all())

    assert (report.event_count, report.breaks) == (40, ())


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE audit_event SET actor = 'x' WHERE event_id = 2",
        "DELETE FROM audit_event WHERE event_id = 2",
        "TRUNCATE audit_event",
        # A setting that turns off usual triggers.
        "SET LOCAL session_replication_role = replica; DELETE FROM audit_event",
    ],
)
def test_given_event_when_changed_or_deleted_then_refused(
    events: PostgresAuditEventsAdapter, engine: Engine, statement: str
) -> None:
    _store(events)
    before = list(events.retrieve_all())

    with pytest.raises(DBAPIError, match="only grows"):
        _run(engine, statement)

    assert list(events.retrieve_all()) == before


def test_given_columns_when_listed_then_each_has_a_change() -> None:
    assert set(CHANGES) == set(audit_event.c.keys()) - {"event_id"}


@pytest.mark.parametrize("column", CHANGES)
def test_given_changed_column_when_checked_then_only_this_event(
    events: PostgresAuditEventsAdapter, engine: Engine, column: str
) -> None:
    _store(events)
    assert _list_breaks(events) == []

    _attack(
        engine,
        f"UPDATE audit_event SET {column} = {CHANGES[column]} "  # noqa: S608
        "WHERE event_id = 3",
    )

    assert _list_breaks(events) == [(3, BreakKind.CHANGED)]


def test_given_deleted_event_when_checked_then_missing(
    events: PostgresAuditEventsAdapter, engine: Engine
) -> None:
    _store(events)

    _attack(engine, "DELETE FROM audit_event WHERE event_id = 3")

    assert _list_breaks(events) == [(4, BreakKind.MISSING)]


def test_given_no_server_when_stored_then_temporary_error() -> None:
    engine = build_engine("postgresql://nobody@127.0.0.1:1/none")

    with pytest.raises(TemporaryError):
        PostgresAuditEventsAdapter(engine).store(ENTRY)


def test_given_events_when_queried_then_newest_that_fit(
    events: PostgresAuditEventsAdapter,
) -> None:
    _store(events)
    events.store(build_entry(actor="other", result=AuditResult.DENIED))
    everything = list(events.retrieve_all())

    page = events.retrieve_newest(AuditQuery(actor=ENTRY.actor, limit=2))
    older = events.retrieve_newest(
        AuditQuery(before=page[-1].seq, object_kind=AuditObjectKind.TRACE)
    )
    denied = events.retrieve_newest(
        AuditQuery(result=AuditResult.DENIED, object_id=ENTRY.object_id)
    )

    assert list(page) == [everything[4], everything[3]]
    assert list(older) == [everything[2], everything[1], everything[0]]
    assert list(denied) == [everything[5]]
    assert not events.retrieve_newest(AuditQuery(action="none"))
