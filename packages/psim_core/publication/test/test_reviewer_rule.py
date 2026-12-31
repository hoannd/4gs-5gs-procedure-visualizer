"""One reviewer, two people for each pack, and who may change the packs."""

from collections.abc import Callable
from pathlib import Path

import pytest

from psim_core.access.usecases.change_reviewer_use_case import (
    ChangeReviewerUseCase,
)
from psim_core.model.artifact_paths import PACK_FILE
from psim_core.model.audit import Caller
from psim_core.model.errors import (
    AccessDeniedError,
    InputDataError,
    NotFoundError,
    SamePersonError,
)
from psim_core.model.evidence_pack import EvidencePack
from psim_core.model.vocabulary import (
    PackStatus,
    PrivacyProfile,
    Role,
)
from psim_core.publication.usecases.read_pack_file_use_case import (
    ReadPackFileUseCase,
)
from psim_core.test.evidence_stages import (
    ADMIN,
    CONTENT_REV,
    CUSTODIAN,
    REVIEWER,
    EvidenceStages,
    build_approval,
    build_fake_stages,
    build_person,
    store_content,
)
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST

OTHER_REVIEWER = build_person("reviewer09", Role.REVIEWER)
OWN_REVIEWER = build_person("custodian01", Role.REVIEWER)
OTHER_REV = "c0ffee222222"
REASON = "the lab needs the real numbers"


def _allow_raw(caller: Caller) -> Caller:
    identity = caller.identity.model_copy(update={"raw_permission": True})
    return caller.model_copy(update={"identity": identity})


RAW_REVIEWER = _allow_raw(REVIEWER)


@pytest.fixture
def events() -> FakeAuditEventsAdapter:
    return FakeAuditEventsAdapter()


@pytest.fixture
def stages(tmp_path: Path, events: FakeAuditEventsAdapter) -> EvidenceStages:
    stages = build_fake_stages(tmp_path)
    stages.events = events
    return stages


@pytest.fixture
def instance_id(stages: EvidenceStages) -> str:
    instance_id = stages.prepare_pack(PLAIN_MANIFEST.manifest_id)
    stages.submit.execute(instance_id, CONTENT_REV, CUSTODIAN)
    return instance_id


def _list(events: FakeAuditEventsAdapter) -> list[tuple[object, ...]]:
    return [
        tuple(event.content[name] for name in ("actor", "action", "result"))
        for event in events.events
    ]


def _change(stages: EvidenceStages, caller: Caller = ADMIN) -> bool:
    return ChangeReviewerUseCase(
        stages.reviewers, stages.guard, stages.time
    ).execute("reviewer09", "the first one left", caller)


def _read_file(
    stages: EvidenceStages, pack_id: str, path: str, caller: Caller
) -> bytes:
    return ReadPackFileUseCase(
        stages.entries, stages.artifacts, stages.guard
    ).execute(pack_id, path, caller)


def test_given_reviewer_when_second_account_acts_then_denied(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    pack_id = stages.approve.execute(
        build_approval(instance_id), REVIEWER
    ).identifier
    stages.publish_pack(pack_id)
    events.events.clear()

    attempts: list[Callable[[], object]] = [
        lambda: stages.approve.execute(
            build_approval(instance_id), OTHER_REVIEWER
        ),
        lambda: stages.withdraw.execute(pack_id, REASON, OTHER_REVIEWER),
        lambda: stages.set_default.execute(pack_id, OTHER_REVIEWER),
        lambda: stages.read_review.execute(
            instance_id, CONTENT_REV, OTHER_REVIEWER
        ),
    ]
    for attempt in attempts:
        with pytest.raises(AccessDeniedError, match="only one"):
            attempt()

    assert _list(events) == [
        ("reviewer09", "approve_pack", "denied"),
        ("reviewer09", "withdraw_pack", "denied"),
        ("reviewer09", "set_default_pack", "denied"),
        ("reviewer09", "view_trace", "denied"),
    ]
    (pack,) = stages.entries.retrieve_packs(INPUTS.trace_id)
    assert pack.status is PackStatus.PUBLISHED


def test_given_no_reviewer_when_review_shown_then_place_stays_free(
    stages: EvidenceStages, instance_id: str
) -> None:
    stages.read_review.execute(instance_id, CONTENT_REV, OTHER_REVIEWER)

    with pytest.raises(InputDataError):
        stages.approve.execute(
            build_approval(instance_id, checks=frozenset()), OTHER_REVIEWER
        )

    # Nor does an approval that failed take the place.
    assert stages.reviewers.retrieve() is None
    stages.approve.execute(build_approval(instance_id), REVIEWER)
    known = stages.reviewers.retrieve()
    assert known is not None
    assert known.label == "reviewer02"


def test_given_admin_when_reviewer_changed_then_only_new_one_acts(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    pack_id = stages.approve.execute(
        build_approval(instance_id), REVIEWER
    ).identifier
    stages.publish_pack(pack_id)
    with pytest.raises(AccessDeniedError):
        _change(stages, OTHER_REVIEWER)

    assert _change(stages)
    assert not _change(stages)

    assert _list(events)[-1] == ("admin03", "change_reviewer", "ok")
    assert events.events[-1].content["reason"] == "the first one left"
    with pytest.raises(AccessDeniedError):
        stages.withdraw_pack(pack_id)
    stages.withdraw.execute(pack_id, REASON, OTHER_REVIEWER)


def test_given_four_eyes_when_own_work_approved_then_denied(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    stages.has_four_eyes = True

    with pytest.raises(SamePersonError):
        stages.approve.execute(build_approval(instance_id), OWN_REVIEWER)

    assert _list(events)[-1] == ("custodian01", "approve_pack", "denied")
    assert not stages.entries.retrieve_packs(INPUTS.trace_id)
    # Two people, and with the switch there can be more than one reviewer.
    assert _change(stages)
    stages.approve.execute(build_approval(instance_id), REVIEWER)


def test_given_own_approval_that_stopped_when_other_continues_then_denied(
    stages: EvidenceStages, instance_id: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    def stop(_: object) -> None:
        raise RuntimeError("the machine stops")

    with monkeypatch.context() as patch:
        patch.setattr(stages.entries, "store_pack", stop)
        with pytest.raises(RuntimeError):
            stages.approve.execute(build_approval(instance_id), OWN_REVIEWER)
    stages.has_four_eyes = True

    # The pack would have the name of the first person.
    with pytest.raises(SamePersonError):
        stages.approve.execute(build_approval(instance_id), REVIEWER)


def test_given_pack_commands_when_done_then_one_event_for_each_change(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    pack_id = stages.approve.execute(
        build_approval(instance_id), REVIEWER
    ).identifier
    stages.publish_pack(pack_id)
    store_content(stages.artifacts, OTHER_REV)
    events.events.clear()

    stages.set_default.execute(pack_id, REVIEWER)
    for _ in range(2):
        stages.activate.execute(OTHER_REV, ADMIN)
        stages.withdraw.execute(pack_id, REASON, REVIEWER)
    with pytest.raises(NotFoundError):
        stages.set_default.execute(pack_id, REVIEWER)

    # The pack was the default already.
    assert _list(events) == [
        ("admin03", "activate_content", "ok"),
        ("reviewer02", "withdraw_pack", "ok"),
    ]
    assert events.events[0].content["details"] == {"replaces": CONTENT_REV}
    assert events.events[1].content["reason"] == REASON


@pytest.mark.parametrize("reason", ["", "IMSI 001010000000001"])
def test_given_wrong_reason_when_withdrawn_then_pack_stays(
    stages: EvidenceStages, instance_id: str, reason: str
) -> None:
    pack_id = stages.approve.execute(
        build_approval(instance_id), REVIEWER
    ).identifier
    stages.publish_pack(pack_id)

    with pytest.raises(InputDataError, match="reason"):
        stages.withdraw.execute(pack_id, reason, REVIEWER)

    (pack,) = stages.entries.retrieve_packs(INPUTS.trace_id)
    assert pack.status is PackStatus.PUBLISHED


def test_given_raw_when_no_permission_or_reason_then_refused(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    raw = PrivacyProfile.RAW
    with pytest.raises(AccessDeniedError):
        stages.approve.execute(
            build_approval(instance_id, privacy_profile=raw, raw_reason=REASON),
            REVIEWER,
        )
    assert _list(events)[-1] == ("reviewer02", "choose_raw_profile", "denied")
    with pytest.raises(InputDataError, match="reason"):
        stages.approve.execute(
            build_approval(instance_id, privacy_profile=raw), RAW_REVIEWER
        )
    with pytest.raises(InputDataError, match="only a raw pack"):
        stages.approve.execute(
            build_approval(instance_id, raw_reason=REASON), RAW_REVIEWER
        )

    assert not stages.entries.retrieve_packs(INPUTS.trace_id)


def test_given_raw_pack_when_approved_then_only_evidence_store_has_it(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    request = build_approval(
        instance_id, privacy_profile=PrivacyProfile.RAW, raw_reason=REASON
    )
    pack_id = stages.approve.execute(request, RAW_REVIEWER).identifier

    assert _list(events)[-2:] == [
        ("reviewer02", "choose_raw_profile", "ok"),
        ("reviewer02", "approve_pack", "ok"),
    ]
    assert events.events[-2].content["reason"] == REASON
    assert stages.approve.execute(request, RAW_REVIEWER).was_cached
    with pytest.raises(InputDataError, match="which is raw"):
        stages.approve.execute(build_approval(instance_id), REVIEWER)
    with pytest.raises(InputDataError, match="real values"):
        stages.publish_pack(pack_id)

    count = len(events.events)
    summary = EvidencePack.from_json(
        _read_file(stages, pack_id, PACK_FILE, RAW_REVIEWER)
    )
    assert summary.privacy_profile is PrivacyProfile.RAW
    for item in summary.files:
        assert _read_file(stages, pack_id, item.path, RAW_REVIEWER)
    assert _list(events)[count:] == [("reviewer02", "view_raw_pack", "ok")]

    for path in ("missing.json", "../other/pack.json", ""):
        with pytest.raises(NotFoundError):
            _read_file(stages, pack_id, path, RAW_REVIEWER)
    with pytest.raises(AccessDeniedError):
        _read_file(stages, pack_id, PACK_FILE, REVIEWER)

    stages.return_review.execute(instance_id, CONTENT_REV, REASON, REVIEWER)
    with pytest.raises(NotFoundError):
        _read_file(stages, pack_id, PACK_FILE, RAW_REVIEWER)
    # The same bindings can go to the viewers with false values.
    stages.publish_pack(stages.approve_pack(instance_id))


def test_given_pack_without_real_values_when_read_then_no_event(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    pack_id = stages.approve.execute(
        build_approval(instance_id), REVIEWER
    ).identifier
    count = len(_list(events))

    summary = EvidencePack.from_json(
        _read_file(stages, pack_id, PACK_FILE, REVIEWER)
    )

    assert summary.privacy_profile is PrivacyProfile.PSEUDONYMIZED
    assert _read_file(stages, pack_id, summary.files[0].path, REVIEWER)
    assert len(_list(events)) == count
    stages.return_review.execute(instance_id, CONTENT_REV, REASON, REVIEWER)
    with pytest.raises(NotFoundError):
        _read_file(stages, pack_id, PACK_FILE, REVIEWER)
