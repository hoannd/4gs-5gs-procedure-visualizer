"""The kind of the input (SAD C.2.4, ADR-PSIM-048)."""

from collections.abc import Sequence

import pytest

from psim_core.detection.input_recognition import (
    RecognizedInput,
    recognize_input,
)
from psim_core.model import ProcedureInstance
from psim_core.model.vocabulary import InputKind
from psim_core.test.catalog_samples import (
    build_context,
    build_correlation,
    build_detection,
    build_instance,
)

CORRELATION = build_correlation()
DETECTION = build_detection(CORRELATION)
UE = build_context(CORRELATION)
LONG = RecognizedInput(InputKind.LONG_TRACE)


def _build(variants: Sequence[str]) -> list[ProcedureInstance]:
    """Build one instance for each variant, one after the other."""
    return [
        build_instance(DETECTION, UE, number).model_copy(
            update={
                "variant_key": variant,
                "t_start": 100 * number,
                "t_end": 100 * number + 50,
            }
        )
        for number, variant in enumerate(variants, start=1)
    ]


@pytest.mark.parametrize(
    ("variants", "proposed"),
    [
        (["4g/1a"], "4g/1a"),
        # The UE attaches and becomes idle before the case.
        (["4g/1a", "4g/3a", "4g/4a"], "4g/4a"),
        # One case can have several procedures, and one of them twice.
        (["5g/1a", "5g/1b"], "5g/1b"),
        (["5g/1a", "5g/1b", "5g/1b"], "5g/1b"),
        # The number of a case can have two digits.
        (["4g/1a", "4g/11a"], "4g/11a"),
        ([], None),
    ],
)
def test_given_one_ue_when_no_case_comes_back_then_one_case(
    variants: list[str], proposed: str | None
) -> None:
    found = recognize_input([UE], _build(variants))

    assert found == RecognizedInput(InputKind.ONE_CASE, proposed)


def test_given_one_ue_when_a_case_comes_back_then_long_trace() -> None:
    variants = ["4g/1a", "4g/3a", "4g/4a", "4g/3b"]

    assert recognize_input([UE], _build(variants)) == LONG


@pytest.mark.parametrize("ues", [0, 2])
def test_given_other_number_of_ues_when_recognized_then_long_trace(
    ues: int,
) -> None:
    contexts = [build_context(CORRELATION, n + 1) for n in range(ues)]

    assert recognize_input(contexts, _build(["4g/1a"])[:ues]) == LONG


def test_given_chain_when_recognized_then_its_parts_do_not_count() -> None:
    attach, chain, update, release = _build(
        ["4g/1a", "4g/5a", "4g/5b", "4g/3a"]
    )
    parent = {"parent": chain.instance_id}
    parts = [item.model_copy(update=parent) for item in (update, release)]

    found = recognize_input([UE], [attach, chain, *parts])

    assert found == RecognizedInput(InputKind.ONE_CASE, "4g/5a")


def test_given_instances_in_other_order_when_recognized_then_time_decides() -> (
    None
):
    instances = _build(["4g/1a", "4g/3a", "4g/4a"])

    found = recognize_input([UE], instances[::-1])

    assert found == RecognizedInput(InputKind.ONE_CASE, "4g/4a")
