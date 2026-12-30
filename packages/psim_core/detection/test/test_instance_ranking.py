"""The order of the instances of a variant (SAD C.7.6)."""

from collections.abc import Sequence
from typing import Any

import pytest

from psim_core.detection.instance_ranking import (
    estimate_bound_steps,
    rank_instances,
)
from psim_core.model import ProcedureInstance
from psim_core.model.scenario import BuiltVariant
from psim_core.model.vocabulary import OutcomeCategory
from psim_core.test.catalog_samples import (
    build_context,
    build_correlation,
    build_detection,
    build_instance,
)
from psim_core.test.signalling_samples import build_screen

CORRELATION = build_correlation()
DETECTION = build_detection(CORRELATION)
UE = build_context(CORRELATION)


def _build(number: int, score: float = 1, **changes: Any) -> ProcedureInstance:
    item = build_instance(DETECTION, UE, number)
    confidence = item.confidence.model_copy(update={"score": score})
    return item.model_copy(update={"confidence": confidence} | changes)


def _list_numbers(
    instances: Sequence[ProcedureInstance],
    steps: dict[int, int],
    partial: dict[int, int],
    wanted: OutcomeCategory = OutcomeCategory.SUCCESS,
) -> list[int]:
    names = {
        int(item.instance_id.rpartition("-")[2]): item.instance_id
        for item in instances
    }
    ranked = rank_instances(
        instances,
        {names[number]: value for number, value in steps.items()},
        {names[number]: value for number, value in partial.items()},
        wanted,
    )
    return [int(r.instance.instance_id.rpartition("-")[2]) for r in ranked]


def test_given_four_criteria_when_ranked_then_first_one_decides_first() -> None:
    # Each instance is better than the next one in one criterion, and worse
    # in all criteria after it.
    instances = [
        _build(1, 0.7, outcome="incomplete::trace-end"),
        _build(2, 0.9),
        _build(3, 0.9),
        _build(4, 0.8),
        _build(5, 0.5),
    ]
    steps = {1: 9, 2: 5, 3: 5, 4: 5, 5: 6}
    partial = {1: 0, 2: 2, 3: 1, 4: 0, 5: 3}

    assert _list_numbers(instances, steps, partial) == [5, 3, 2, 4, 1]


def test_given_wanted_failure_when_ranked_then_failures_come_first() -> None:
    instances = [_build(1), _build(2, 0.5, outcome="failure::reject")]

    found = _list_numbers(instances, {}, {}, OutcomeCategory.FAILURE)

    assert found == [2, 1]


def test_given_equal_instances_when_ranked_then_trace_order_stays() -> None:
    assert _list_numbers([_build(1), _build(2)], {}, {}) == [1, 2]


def test_given_two_variants_when_ranked_then_each_has_a_first_one() -> None:
    instances = [
        _build(1, 0.5),
        _build(2, variant_key="4g/3a"),
        _build(3, 0.9),
    ]

    ranked = rank_instances(instances, {}, {})

    assert [
        (item.instance.variant_key, item.rank, item.instance.confidence.score)
        for item in ranked
    ] == [("4g/1a", 1, 0.9), ("4g/1a", 2, 0.5), ("4g/3a", 1, 1)]
    assert {item.expected_steps for item in ranked} == {None}


@pytest.mark.parametrize(
    ("interfaces", "ciphered", "expected"),
    [
        # The sample has three steps on Radio, two on Core and one on Air.
        ({"Radio", "Core"}, 0, 5),
        ({"Radio"}, 0, 3),
        # No capture can have the step on Air.
        ({"Radio", "Core", "Air"}, 0, 5),
        ({"Radio", "Core"}, 2, 3),
        ({"Radio"}, 7, 0),
    ],
)
def test_given_interfaces_when_estimated_then_steps_that_can_have_a_message(
    interfaces: set[str], ciphered: int, expected: int
) -> None:
    scenario = BuiltVariant.model_construct(screens=(build_screen(),))
    instance = _build(1, ciphered_count=ciphered)

    assert estimate_bound_steps(scenario, instance, interfaces) == expected
