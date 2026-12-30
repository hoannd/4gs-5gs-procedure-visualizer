import pytest

from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.jobs import Requester
from psim_core.model.vocabulary import (
    ActorMethod,
    PrivacyProfile,
    TraceStatus,
)
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.publication.pseudonym_secrets import open_secret
from psim_core.publication.usecases.renew_pseudonym_secret_use_case import (
    RenewPseudonymSecretUseCase,
)
from psim_core.test.audit_samples import NOW
from psim_core.test.catalog_samples import (
    TRACE,
    TRACE_ID,
    build_context,
    build_correlation,
    build_detection,
    build_instance,
    build_pack,
)
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_pseudonym_secrets_adapter import (
    FakePseudonymSecretsAdapter,
)
from psim_core.test.fake_reviewer_adapter import FakeReviewerAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter

CORRELATION = build_correlation()
DETECTION = build_detection(CORRELATION)
RAW_PACK = build_pack(
    build_instance(DETECTION, build_context(CORRELATION))
).model_copy(update={"privacy_profile": PrivacyProfile.RAW})
FALSE_PACK = RAW_PACK.model_copy(
    update={"privacy_profile": PrivacyProfile.PSEUDONYMIZED}
)
PERSON = Requester(subject="custodian01", method=ActorMethod.CLI)


def test_given_new_trace_when_opened_twice_then_one_secret() -> None:
    secrets = FakePseudonymSecretsAdapter()

    first = open_secret(secrets, TRACE_ID, [RAW_PACK])

    assert open_secret(secrets, TRACE_ID, [RAW_PACK, FALSE_PACK]) == first


def test_given_lost_secret_when_pack_has_false_values_then_refused() -> None:
    secrets = FakePseudonymSecretsAdapter()

    with pytest.raises(InputDataError, match="is lost"):
        open_secret(secrets, TRACE_ID, [RAW_PACK, FALSE_PACK])

    assert secrets.values == {}


class _World:
    def __init__(self) -> None:
        self.secrets = FakePseudonymSecretsAdapter()
        self.entries = FakeCatalogEntriesAdapter()
        self.entries.store_trace(TRACE)
        self.events = FakeAuditEventsAdapter()
        self.use_case = RenewPseudonymSecretUseCase(
            self.secrets,
            self.entries,
            AccessGuard(
                self.events,
                FakeTimeAdapter(NOW),
                ReviewerRule(FakeReviewerAdapter()),
            ),
        )


def test_given_lost_secret_when_renewed_then_event_and_other_secret() -> None:
    world = _World()
    old = world.secrets.create(TRACE_ID)
    world.secrets.remove(TRACE_ID)

    world.use_case.execute(TRACE_ID, "restored from a backup", PERSON)

    new = open_secret(world.secrets, TRACE_ID, [FALSE_PACK])
    assert new != old
    (event,) = world.events.events
    assert event.content["action"] == "manage_keys"
    assert event.content["object_id"] == TRACE_ID
    assert event.content["reason"] == "restored from a backup"
    assert event.content["details"] == {"kind": "pseudonym_secret"}
    assert new.hex() not in str(event)


def test_given_secret_in_store_when_renewed_then_it_stays() -> None:
    world = _World()
    old = world.secrets.create(TRACE_ID)

    with pytest.raises(ConflictError):
        world.use_case.execute(TRACE_ID, "no need", PERSON)

    assert world.secrets.retrieve(TRACE_ID) == old
    assert world.events.events == []


def test_given_unknown_trace_when_renewed_then_not_found() -> None:
    world = _World()

    with pytest.raises(NotFoundError):
        world.use_case.execute(f"sha256:{'0' * 64}", "any", PERSON)

    assert world.secrets.values == {}


def test_given_purged_trace_when_renewed_then_no_new_secret() -> None:
    world = _World()
    world.entries.store_trace_status(TRACE_ID, TraceStatus.PURGED)

    with pytest.raises(ConflictError, match="was deleted"):
        world.use_case.execute(TRACE_ID, "any", PERSON)

    assert world.secrets.values == {}
