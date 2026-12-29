from collections.abc import Callable

import pytest
from pydantic import JsonValue

from psim_core.access.audit_chain import (
    BreakKind,
    ChainBreak,
    ChainReport,
    check_chain,
)
from psim_core.access.usecases.verify_audit_log_use_case import (
    VerifyAuditLogUseCase,
)
from psim_core.model.audit import AuditAnchor, AuditEvent
from psim_core.test.audit_samples import ENTRY, build_entry
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter

COUNT = 5


@pytest.fixture
def events() -> list[AuditEvent]:
    log = FakeAuditEventsAdapter()
    for number in range(COUNT):
        log.store(build_entry(session_id=f"s-{number}"))
    return log.events


def _list_breaks(report: ChainReport) -> list[ChainBreak]:
    return list(report.breaks)


def _get_anchor(event: AuditEvent) -> AuditAnchor:
    return AuditAnchor(seq=event.seq, hash=event.hash)


def test_given_log_when_checked_then_no_break_and_next_anchor() -> None:
    log = FakeAuditEventsAdapter()
    use_case = VerifyAuditLogUseCase(log)
    assert use_case.execute() == ChainReport(0, None, ())

    log.store(ENTRY)
    second = _get_anchor(log.store(ENTRY))

    assert use_case.execute(second) == ChainReport(2, second, ())


@pytest.mark.parametrize("place", range(COUNT))
@pytest.mark.parametrize(
    "change",
    [
        lambda event: event._replace(
            content={**event.content, "actor": "custodian02"}
        ),
        lambda event: event._replace(prev_hash="0" * 64),
        lambda event: event._replace(hash="0" * 64),
    ],
    ids=["content", "prev_hash", "hash"],
)
def test_given_changed_event_when_checked_then_only_this_event(
    events: list[AuditEvent],
    place: int,
    change: Callable[[AuditEvent], AuditEvent],
) -> None:
    events[place] = change(events[place])

    report = check_chain(events)

    assert _list_breaks(report) == [(place + 1, BreakKind.CHANGED)]


def test_given_value_without_hash_when_checked_then_changed(
    events: list[AuditEvent],
) -> None:
    details: JsonValue = {"files": 1.5}
    content = {**events[2].content, "details": details}
    events[2] = events[2]._replace(content=content)

    assert _list_breaks(check_chain(events)) == [(3, BreakKind.CHANGED)]


def test_given_event_with_new_hash_when_checked_then_next_is_not_linked(
    events: list[AuditEvent],
) -> None:
    changed = events[1]._replace(content=build_entry(actor="x").build_content())
    events[1] = changed._replace(hash=changed.compute_hash())

    assert _list_breaks(check_chain(events)) == [(3, BreakKind.NOT_LINKED)]


def test_given_removed_event_when_checked_then_missing(
    events: list[AuditEvent],
) -> None:
    del events[2]
    assert _list_breaks(check_chain(events)) == [(4, BreakKind.MISSING)]
    del events[0]
    assert _list_breaks(check_chain(events)) == [
        (2, BreakKind.MISSING),
        (4, BreakKind.MISSING),
    ]


def test_given_lost_end_or_new_chain_when_checked_then_only_anchor_tells(
    events: list[AuditEvent],
) -> None:
    anchor = _get_anchor(events[-1])
    other = FakeAuditEventsAdapter()
    for _ in events:
        other.store(build_entry(actor="custodian02"))

    for log in (events[:-1], other.events):
        assert not check_chain(log).breaks
        report = check_chain(log, anchor)
        assert _list_breaks(report) == [(COUNT, BreakKind.ANCHOR)]


@pytest.mark.parametrize("kind", BreakKind)
def test_given_break_when_described_then_number_of_the_event(
    kind: BreakKind,
) -> None:
    assert "event 7" in ChainBreak(7, kind).describe()
