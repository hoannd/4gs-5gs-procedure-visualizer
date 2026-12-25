"""Test the rules that the entities of the catalog keep."""

from typing import Any

import pytest
from pydantic import BaseModel, ValidationError

from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import parse_run_counter
from psim_core.model.jobs import JobRequest
from psim_core.model.vocabulary import (
    BindingState,
    ClosingReason,
    InstanceOrigin,
    ReviewStatus,
    Stage,
)
from psim_core.test.catalog_entries_contract import CONTEXT, INSTANCE
from psim_core.test.catalog_samples import TRACE, TRACE_ID, build_binding

OTHER_RUN = "0" * 12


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
    ],
)
def test_given_wrong_entity_when_built_then_refused(
    entity: BaseModel, change: dict[str, Any]
) -> None:
    values = {name: getattr(entity, name) for name in type(entity).model_fields}
    type(entity)(**values)

    with pytest.raises(ValidationError):
        type(entity)(**values | change)


@pytest.mark.parametrize("stage", Stage)
def test_given_stage_when_requested_then_scope_must_fit(stage: Stage) -> None:
    instance_id = INSTANCE.instance_id
    needs_instance = stage in {Stage.BIND, Stage.DETAIL, Stage.PUBLISH}
    right, wrong = (
        (instance_id, None) if needs_instance else (None, instance_id)
    )

    JobRequest(stage=stage, trace_id=TRACE_ID, instance_id=right)
    with pytest.raises(ValidationError):
        JobRequest(stage=stage, trace_id=TRACE_ID, instance_id=wrong)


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
