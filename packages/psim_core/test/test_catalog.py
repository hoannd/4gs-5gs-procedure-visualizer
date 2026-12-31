"""Test the rules that the entities of the catalog keep."""

from typing import Any

import pytest
from pydantic import BaseModel, ValidationError

from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import parse_run_counter
from psim_core.model.jobs import (
    ApproveDecision,
    DecipherRequest,
    DecisionRequest,
    IngestRequest,
    JobError,
    JobId,
    JobOutcome,
    JobRequest,
    Requester,
    UploadReference,
)
from psim_core.model.uploads import UploadRequest
from psim_core.model.vocabulary import (
    ActorMethod,
    BindingState,
    ClosingReason,
    InstanceOrigin,
    ReviewCheck,
    ReviewStatus,
    Stage,
    TraceClass,
)
from psim_core.test.catalog_entries_contract import CONTEXT, INSTANCE
from psim_core.test.catalog_samples import TRACE, TRACE_ID, build_binding
from psim_core.test.pipeline_samples import TOPOLOGY

OTHER_RUN = "0" * 12
INGEST = IngestRequest(
    trace_class=TraceClass.LAB,
    files=(UploadReference(upload_id=f"up-{'0' * 32}", capture_point="core"),),
)
DECISION = DecisionRequest(
    decision=ApproveDecision(
        content_rev="c0ffee1", checks=(ReviewCheck.VARIANT,)
    ),
    requester=Requester(subject="reviewer02", method=ActorMethod.OIDC),
)


@pytest.mark.parametrize(
    ("entity", "change"),
    [
        pytest.param(TRACE, {"last_ts": 0}, id="trace_ends_first"),
        pytest.param(CONTEXT, {"last_ts": 0}, id="context_ends_first"),
        pytest.param(
            CONTEXT, {"ue_id": f"ue-{OTHER_RUN}-1"}, id="context_of_other_run"
        ),
        pytest.param(
            INSTANCE,
            {"instance_id": f"pi-{OTHER_RUN}-1"},
            id="instance_of_other_run",
        ),
        pytest.param(
            INSTANCE, {"parent": f"pi-{OTHER_RUN}-1"}, id="parent_of_other_run"
        ),
        pytest.param(
            INSTANCE,
            {"origin": InstanceOrigin.MANUAL, "closed_by": None},
            id="manual_with_detected_id",
        ),
        pytest.param(INSTANCE, {"closed_by": None}, id="no_closing_reason"),
        pytest.param(
            INSTANCE.model_copy(
                update={
                    "instance_id": f"{INSTANCE.instance_id[:-1]}m1",
                    "origin": InstanceOrigin.MANUAL,
                    "closed_by": None,
                }
            ),
            {"closed_by": ClosingReason.END},
            id="manual_with_closing_reason",
        ),
        pytest.param(
            build_binding(INSTANCE),
            {"review_status": ReviewStatus.APPROVED},
            id="approved_without_reviewer",
        ),
        pytest.param(
            build_binding(INSTANCE),
            {"state": BindingState.BOUND_MULTI},
            id="state_needs_more_messages",
        ),
        pytest.param(
            build_binding(INSTANCE),
            {"message_keys": ("1.0", "1.0")},
            id="message_twice",
        ),
        pytest.param(
            build_binding(INSTANCE, message_keys=()),
            {"reason": None},
            id="no_packet_without_reason",
        ),
        pytest.param(
            build_binding(INSTANCE, message_keys=()),
            {"reason": " "},
            id="no_packet_with_blank_reason",
        ),
    ],
)
def test_given_wrong_entity_when_built_then_refused(
    entity: BaseModel, change: dict[str, Any]
) -> None:
    values = {name: getattr(entity, name) for name in type(entity).model_fields}
    type(entity)(**values)

    with pytest.raises(ValidationError):
        type(entity)(**values | change)


@pytest.mark.parametrize(
    "stage", [s for s in Stage if s not in {Stage.INGEST, Stage.DECIPHER}]
)
def test_given_stage_when_requested_then_scope_must_fit(stage: Stage) -> None:
    instance_id = INSTANCE.instance_id
    needs_instance = stage in {Stage.BIND, Stage.DETAIL, Stage.PUBLISH}
    right, wrong = (
        (instance_id, None) if needs_instance else (None, instance_id)
    )

    is_decision = stage is Stage.PUBLISH
    values: dict[str, Any] = {
        "stage": stage,
        "trace_id": TRACE_ID,
        "instance_id": right,
        "decision": DECISION if is_decision else None,
    }

    # The queue keeps the request as JSON.
    request = JobRequest(**values)
    assert JobRequest.from_document(request.model_dump(mode="json")) == request
    changes: tuple[dict[str, Any], ...] = (
        {"instance_id": wrong},
        {"trace_id": None},
        {"ingest": INGEST},
        {"decision": None if is_decision else DECISION},
    )
    for change in changes:
        with pytest.raises(ValidationError):
            JobRequest(**(values | change))


def test_given_ingest_when_requested_then_uploads_and_no_trace() -> None:
    JobRequest(stage=Stage.INGEST, ingest=INGEST)
    with pytest.raises(ValidationError):
        JobRequest(stage=Stage.INGEST)
    with pytest.raises(ValidationError):
        JobRequest(stage=Stage.INGEST, ingest=INGEST, trace_id=TRACE_ID)


def test_given_decipher_when_requested_then_choices_for_the_same_trace() -> (
    None
):
    choices = DecipherRequest(
        topology=TOPOLOGY.model_copy(update={"trace": TRACE_ID}),
        requester=Requester(subject="custodian01", method=ActorMethod.OIDC),
    )
    for stage in (Stage.PROBE, Stage.DECIPHER):
        JobRequest(stage=stage, trace_id=TRACE_ID, decipher=choices)
    other = f"sha256:{'0' * 64}"
    for stage, trace_id, decipher in (
        (Stage.DECIPHER, TRACE_ID, None),
        (Stage.DECIPHER, other, choices),
        (Stage.INDEX, TRACE_ID, choices),
    ):
        with pytest.raises(ValidationError):
            JobRequest(stage=stage, trace_id=trace_id, decipher=decipher)


def test_given_outcome_when_built_then_result_or_error() -> None:
    error = JobError(code="tool.failed", detail="no answer")

    JobOutcome(job_id=JobId(1), error=error)
    with pytest.raises(ValidationError):
        JobOutcome(job_id=JobId(1))
    with pytest.raises(ValidationError):
        JobOutcome(job_id=JobId(1), result="x", error=error)


@pytest.mark.parametrize(
    "name", ["", ".hidden", "..", "a/b", "a\\b", "a\nb", "a\0b", "x" * 256]
)
def test_given_name_with_path_when_upload_requested_then_refused(
    name: str,
) -> None:
    UploadRequest(name="vết 1.pcapng", size=1, sha256="0" * 64)
    with pytest.raises(ValidationError):
        UploadRequest(name=name, size=1, sha256="0" * 64)


def test_given_context_when_printed_then_identifier_value_is_hidden() -> None:
    assert "192.0.2.1" not in repr(CONTEXT)


def test_given_instance_ids_when_sorted_then_manual_ones_are_last() -> None:
    ids = ["pi-0-m1", "pi-0-10", "pi-0-2"]

    assert sorted(ids, key=parse_run_counter) == [
        "pi-0-2",
        "pi-0-10",
        "pi-0-m1",
    ]


@pytest.mark.parametrize("text", ["", "pi-0-", "pi-0-mm1", "pi-0-x"])
def test_given_id_without_counter_when_parsed_then_refused(text: str) -> None:
    with pytest.raises(InputDataError):
        parse_run_counter(text)
