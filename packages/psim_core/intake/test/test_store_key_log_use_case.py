import pytest

from psim_core.intake.usecases.store_key_log_use_case import (
    StoreKeyLogUseCase,
)
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.jobs import Requester
from psim_core.model.vocabulary import (
    ActorMethod,
    KeyKind,
    TraceClass,
    TraceStatus,
)
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.test.audit_samples import NOW
from psim_core.test.catalog_samples import TRACE, TRACE_ID
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_keys_adapter import FakeKeysAdapter
from psim_core.test.fake_reviewer_adapter import FakeReviewerAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter

SECRET = "cd" * 48
KEY_LOG = f"CLIENT_RANDOM {'ab' * 32} {SECRET}\n".encode()
PERSON = Requester(subject="custodian01", method=ActorMethod.CLI)


class _World:
    def __init__(self, trace_class: TraceClass = TraceClass.LAB) -> None:
        self.keys = FakeKeysAdapter()
        self.entries = FakeCatalogEntriesAdapter()
        self.entries.store_trace(
            TRACE.model_copy(update={"trace_class": trace_class})
        )
        self.events = FakeAuditEventsAdapter()
        self.use_case = StoreKeyLogUseCase(
            self.keys,
            self.entries,
            AccessGuard(
                self.events,
                FakeTimeAdapter(NOW),
                ReviewerRule(FakeReviewerAdapter()),
            ),
        )


def test_given_lab_trace_when_key_stored_then_event_has_no_value() -> None:
    world = _World()

    assert world.use_case.execute(TRACE_ID, "k-1", KEY_LOG, PERSON) == 1

    assert world.keys.retrieve("k-1") == KEY_LOG
    key = world.entries.retrieve_key_reference("k-1")
    assert key.kind is KeyKind.TLS_KEYLOG
    assert key.scope == {"trace": TRACE_ID}
    (event,) = world.events.events
    assert event.content["action"] == "manage_keys"
    assert event.content["object_id"] == "k-1"
    assert event.content["actor"] == "custodian01"
    assert SECRET not in str(event)


def test_given_real_trace_when_key_stored_then_refused() -> None:
    world = _World(TraceClass.REAL)

    with pytest.raises(InputDataError, match="lab traces only"):
        world.use_case.execute(TRACE_ID, "k-1", KEY_LOG, PERSON)

    assert world.keys.values == {}


def test_given_used_id_when_other_key_stored_then_conflict() -> None:
    world = _World()
    world.use_case.execute(TRACE_ID, "k-1", KEY_LOG, PERSON)

    with pytest.raises(ConflictError):
        world.use_case.execute(TRACE_ID, "k-1", KEY_LOG * 2, PERSON)

    assert world.keys.retrieve("k-1") == KEY_LOG


def test_given_unknown_trace_when_key_stored_then_not_found() -> None:
    world = _World()

    with pytest.raises(NotFoundError):
        world.use_case.execute(f"sha256:{'0' * 64}", "k-1", KEY_LOG, PERSON)


def test_given_purged_trace_when_key_stored_then_refused() -> None:
    world = _World()
    world.entries.store_trace_status(TRACE_ID, TraceStatus.PURGED)

    with pytest.raises(ConflictError, match="was deleted"):
        world.use_case.execute(TRACE_ID, "k-1", KEY_LOG, PERSON)

    assert world.keys.values == {}
