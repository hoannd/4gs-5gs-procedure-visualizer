import pytest

from psim_core.model.access import Action, TraceAccess
from psim_core.model.errors import (
    AccessDeniedError,
    HiddenTraceError,
    TemporaryError,
)
from psim_core.model.vocabulary import AuditResult, Role, TraceClass
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.test.audit_samples import (
    ENTRY,
    NOW,
    TRACE_OBJECT,
    build_caller,
)
from psim_core.test.catalog_samples import TRACE_ID
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_reviewer_adapter import FakeReviewerAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter

LAB = TraceAccess(trace_id=TRACE_ID, trace_class=TraceClass.LAB)
REAL = TraceAccess(trace_id=TRACE_ID, trace_class=TraceClass.REAL)


@pytest.fixture
def events() -> FakeAuditEventsAdapter:
    return FakeAuditEventsAdapter()


@pytest.fixture
def guard(events: FakeAuditEventsAdapter) -> AccessGuard:
    return AccessGuard(
        events, FakeTimeAdapter(NOW), ReviewerRule(FakeReviewerAdapter())
    )


def test_given_permission_when_checked_then_role_and_no_event(
    guard: AccessGuard, events: FakeAuditEventsAdapter
) -> None:
    caller = build_caller(Role.TRACE_CUSTODIAN)

    requester = guard.check(caller, Action.VIEW_TRACE, TRACE_OBJECT, LAB)

    assert requester.role is Role.TRACE_CUSTODIAN
    assert not events.events


@pytest.mark.parametrize(
    ("trace", "error"), [(LAB, AccessDeniedError), (REAL, HiddenTraceError)]
)
def test_given_refusal_when_checked_then_one_denied_event(
    guard: AccessGuard,
    events: FakeAuditEventsAdapter,
    trace: TraceAccess,
    error: type[AccessDeniedError],
) -> None:
    with pytest.raises(error):
        guard.check(
            build_caller(Role.VIEWER), Action.RUN_PIPELINE, TRACE_OBJECT, trace
        )

    (event,) = events.events
    assert event.content == {
        "at": "2026-12-29T12:00:00.120000Z",
        "actor": "custodian01",
        "actor_method": "oidc",
        "action": "run_pipeline",
        "object_kind": "trace",
        "object_id": TRACE_ID,
        "result": "denied",
        "origin_address": "192.0.2.7",
        "session_id": "s-1",
        "details": {},
    }


def test_given_operation_when_recorded_then_event_has_all_fields(
    guard: AccessGuard, events: FakeAuditEventsAdapter
) -> None:
    requester = guard.check(
        build_caller(Role.TRACE_CUSTODIAN), Action.UPLOAD_TRACE, TRACE_OBJECT
    )
    guard.record(
        requester,
        ENTRY.action,
        TRACE_OBJECT,
        result=AuditResult.OK,
        reason=ENTRY.reason,
        details=ENTRY.details,
    )

    assert events.events[0].content == ENTRY.build_content()


def test_given_no_log_when_refused_then_still_no_permission(
    guard: AccessGuard,
    events: FakeAuditEventsAdapter,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: object) -> None:
        raise TemporaryError("the database does not answer")

    monkeypatch.setattr(events, "store", fail)

    with pytest.raises(TemporaryError):
        guard.check(build_caller(), Action.UPLOAD_TRACE, TRACE_OBJECT)
