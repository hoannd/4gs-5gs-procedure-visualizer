"""Rules of the review: who does what, in which order, and its events."""

from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest

from psim_core.model.artifact_paths import (
    EVIDENCE_INDEX_PATH,
    get_message_detail_path,
)
from psim_core.model.audit import Caller
from psim_core.model.errors import (
    AccessDeniedError,
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.vocabulary import (
    PackStatus,
    ReviewState,
    ReviewStatus,
    Role,
    TraceClass,
)
from psim_core.test.catalog_samples import CREATED_AT, TRACE
from psim_core.test.evidence_stages import (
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
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST

OTHER_REV = "c0ffee222222"
COMMENT = "step s2 has the wrong message"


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
    return stages.prepare_pack(PLAIN_MANIFEST.manifest_id)


def _submit(stages: EvidenceStages, instance_id: str) -> None:
    stages.submit.execute(instance_id, CONTENT_REV, CUSTODIAN)


def _return(stages: EvidenceStages, instance_id: str) -> None:
    stages.return_review.execute(instance_id, CONTENT_REV, COMMENT, REVIEWER)


def _read_statuses(stages: EvidenceStages) -> list[PackStatus]:
    return [p.status for p in stages.entries.retrieve_packs(INPUTS.trace_id)]


def _read_bindings(
    stages: EvidenceStages, instance_id: str
) -> set[tuple[ReviewStatus, str | None]]:
    return {
        (item.review_status, item.reviewed_by)
        for item in stages.entries.retrieve_bindings(instance_id, CONTENT_REV)
    }


def _list_events(events: FakeAuditEventsAdapter) -> list[tuple[Any, ...]]:
    return [
        tuple(
            event.content.get(name)
            for name in ("actor", "action", "object_id", "result")
        )
        for event in events.events
    ]


def test_given_review_when_done_then_each_step_has_its_event(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    _submit(stages, instance_id)
    _return(stages, instance_id)
    pack_id = stages.approve_pack(instance_id)
    assert not stages.artifacts.exists(EVIDENCE_INDEX_PATH)
    stages.publish_pack(pack_id)

    binding_set = f"{instance_id}@{CONTENT_REV}"
    assert _list_events(events) == [
        ("custodian01", "submit_review", binding_set, "ok"),
        ("reviewer02", "claim_reviewer_role", "reviewer02", "ok"),
        ("reviewer02", "return_review", binding_set, "ok"),
        ("custodian01", "submit_review", binding_set, "ok"),
        ("reviewer02", "approve_pack", binding_set, "ok"),
        ("reviewer02", "publish_pack", pack_id, "ok"),
    ]
    assert events.events[2].content["reason"] == COMMENT
    assert events.events[4].content["details"] == {
        "pack": pack_id,
        "self_approved": False,
        "privacy_profile": "pseudonymized",
        "checks": 8,
        "confirmed_steps": 0,
    }


def test_given_same_steps_when_repeated_then_no_second_event(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    pack_id = stages.approve_pack(instance_id)
    stages.publish_pack(pack_id)
    count = len(events.events)

    assert stages.approve.execute(
        build_approval(instance_id), REVIEWER
    ).was_cached
    assert stages.publish_pack(pack_id).was_cached

    assert len(events.events) == count


@pytest.mark.parametrize(
    ("approver", "expected"),
    [
        (build_person("custodian01", Role.REVIEWER), True),
        (REVIEWER, False),
    ],
)
def test_given_approver_when_same_person_then_event_tells_it(
    stages: EvidenceStages,
    instance_id: str,
    events: FakeAuditEventsAdapter,
    approver: Caller,
    *,
    expected: bool,
) -> None:
    _submit(stages, instance_id)

    stages.approve.execute(build_approval(instance_id), approver)

    details = events.events[-1].content["details"]
    assert isinstance(details, dict)
    assert details["self_approved"] is expected


def test_given_login_with_subject_when_approved_on_server_then_same_person(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    identity = CUSTODIAN.identity.model_copy(update={"subject": "0b7c-41"})
    stages.submit.execute(
        instance_id,
        CONTENT_REV,
        CUSTODIAN.model_copy(update={"identity": identity}),
    )

    stages.approve.execute(
        build_approval(instance_id), build_person("custodian01", Role.REVIEWER)
    )

    details = events.events[-1].content["details"]
    assert isinstance(details, dict)
    assert details["self_approved"] is True


def test_given_no_submission_when_approved_or_returned_then_refused(
    stages: EvidenceStages, instance_id: str
) -> None:
    with pytest.raises(InputDataError, match="review submit"):
        stages.approve.execute(build_approval(instance_id), REVIEWER)
    with pytest.raises(InputDataError, match="do not wait"):
        _return(stages, instance_id)
    _submit(stages, instance_id)
    _return(stages, instance_id)
    with pytest.raises(InputDataError, match="review submit"):
        stages.approve.execute(build_approval(instance_id), REVIEWER)
    with pytest.raises(InputDataError, match="do not wait"):
        _return(stages, instance_id)

    assert _read_statuses(stages) == []


def test_given_submission_when_bound_again_then_bindings_stay(
    stages: EvidenceStages, instance_id: str
) -> None:
    _submit(stages, instance_id)
    assert stages.bind.execute(instance_id, CONTENT_REV).was_cached
    assert stages.submit.execute(instance_id, CONTENT_REV, CUSTODIAN).was_cached

    _return(stages, instance_id)

    assert not stages.bind.execute(instance_id, CONTENT_REV).was_cached


def test_given_approved_pack_when_returned_then_nobody_can_publish_it(
    stages: EvidenceStages, instance_id: str
) -> None:
    pack_id = stages.approve_pack(instance_id)

    _return(stages, instance_id)

    with pytest.raises(InputDataError, match="withdrawn"):
        stages.publish_pack(pack_id)
    assert _read_bindings(stages, instance_id) == {(ReviewStatus.DRAFT, None)}
    assert not stages.artifacts.exists(EVIDENCE_INDEX_PATH)
    second = stages.approve_pack(instance_id)
    stages.publish_pack(second)
    assert _read_statuses(stages) == [
        PackStatus.WITHDRAWN,
        PackStatus.PUBLISHED,
    ]


def test_given_published_pack_when_returned_then_withdrawal_comes_first(
    stages: EvidenceStages, instance_id: str
) -> None:
    pack_id = stages.approve_pack(instance_id)
    stages.publish_pack(pack_id)

    with pytest.raises(InputDataError, match="withdraw it first"):
        _return(stages, instance_id)

    assert _read_statuses(stages) == [PackStatus.PUBLISHED]


def test_given_withdrawn_pack_when_reviewed_again_then_new_pack(
    stages: EvidenceStages, instance_id: str
) -> None:
    first = stages.approve_pack(instance_id)
    stages.publish_pack(first)
    stages.withdraw_pack(first)
    with pytest.raises(InputDataError, match="withdrawn"):
        stages.publish_pack(first)
    with pytest.raises(InputDataError, match="new review"):
        stages.approve.execute(build_approval(instance_id), REVIEWER)

    second = stages.approve_pack(instance_id)
    stages.publish_pack(second)

    assert second != first
    assert _read_statuses(stages) == [
        PackStatus.WITHDRAWN,
        PackStatus.PUBLISHED,
    ]
    assert _read_bindings(stages, instance_id) == {
        (ReviewStatus.PUBLISHED, "reviewer02")
    }


def test_given_two_approved_packs_when_newer_visible_then_older_refused(
    stages: EvidenceStages, instance_id: str
) -> None:
    store_content(stages.artifacts, OTHER_REV)
    stages.prepare_pack(PLAIN_MANIFEST.manifest_id, OTHER_REV)
    first = stages.approve_pack(instance_id)
    second = stages.approve_pack(instance_id, content_rev=OTHER_REV)
    stages.publish_pack(second)

    with pytest.raises(ConflictError, match="after the approval"):
        stages.publish_pack(first)

    assert _read_statuses(stages) == [
        PackStatus.APPROVED,
        PackStatus.PUBLISHED,
    ]


def test_given_approval_that_stopped_when_repeated_then_first_time_stays(
    stages: EvidenceStages,
    instance_id: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _submit(stages, instance_id)
    with monkeypatch.context() as patch:

        def stop(_: object) -> None:
            raise RuntimeError("the machine stops")

        patch.setattr(stages.entries, "store_pack", stop)
        with pytest.raises(RuntimeError):
            stages.approve.execute(build_approval(instance_id), REVIEWER)
    with pytest.raises(InputDataError, match="approve them again"):
        _submit(stages, instance_id)
    stages.time.now += timedelta(days=1)

    stages.approve.execute(build_approval(instance_id), REVIEWER)

    (pack,) = stages.entries.retrieve_packs(INPUTS.trace_id)
    review = stages.entries.retrieve_review(instance_id, CONTENT_REV)
    assert review.state is ReviewState.APPROVED
    assert pack.approved_at == review.decided_at == CREATED_AT


@pytest.mark.parametrize(
    "comment", ["", "  ", "x" * 501, "IMSI 001010000000001"]
)
def test_given_wrong_comment_when_returned_then_review_stays(
    stages: EvidenceStages, instance_id: str, comment: str
) -> None:
    _submit(stages, instance_id)

    with pytest.raises(InputDataError, match="comment"):
        stages.return_review.execute(
            instance_id, CONTENT_REV, comment, REVIEWER
        )

    review = stages.entries.retrieve_review(instance_id, CONTENT_REV)
    assert review.state is ReviewState.SUBMITTED


def test_given_wrong_role_when_asked_then_denied_event(
    stages: EvidenceStages, instance_id: str, events: FakeAuditEventsAdapter
) -> None:
    with pytest.raises(AccessDeniedError):
        stages.submit.execute(instance_id, CONTENT_REV, REVIEWER)
    _submit(stages, instance_id)
    with pytest.raises(AccessDeniedError):
        stages.approve.execute(build_approval(instance_id), CUSTODIAN)
    with pytest.raises(AccessDeniedError):
        stages.return_review.execute(
            instance_id, CONTENT_REV, COMMENT, CUSTODIAN
        )

    denied = [item[1] for item in _list_events(events) if item[3] == "denied"]
    assert denied == ["submit_review", "approve_pack", "return_review"]


def test_given_real_trace_when_not_on_list_then_it_does_not_exist(
    stages: EvidenceStages,
) -> None:
    entries = FakeCatalogEntriesAdapter()
    entries.store_trace(
        TRACE.model_copy(update={"trace_class": TraceClass.REAL})
    )
    entries.store_manifest(PLAIN_MANIFEST, "custodian01", CREATED_AT)
    stages.entries = entries
    instance_id = stages.prepare_pack(PLAIN_MANIFEST.manifest_id)

    with pytest.raises(NotFoundError, match=instance_id):
        _submit(stages, instance_id)


def test_given_message_without_detail_when_submitted_then_refused(
    stages: EvidenceStages, instance_id: str
) -> None:
    stages.artifacts.remove(
        get_message_detail_path(
            INPUTS.trace_id, PLAIN_MANIFEST.manifest_id, "1.0"
        )
    )

    with pytest.raises(InputDataError, match="psim detail"):
        _submit(stages, instance_id)


def test_given_bindings_when_shown_then_facts_for_each_question(
    stages: EvidenceStages, instance_id: str
) -> None:
    sheet = stages.read_review.execute(instance_id, CONTENT_REV, REVIEWER)
    assert sheet.review is None
    assert sheet.instance.variant_key == "4g/3a"
    assert sheet.roles == {
        "gate": "Gate",
        "office": "Office",
        "station": "Station",
    }
    assert list(sheet.missing_packets) == ["4g/3a/main/s5"]
    assert not sheet.steps_to_confirm

    _submit(stages, instance_id)

    sheet = stages.read_review.execute(instance_id, CONTENT_REV, REVIEWER)
    assert sheet.review is not None
    assert sheet.review.state is ReviewState.SUBMITTED
