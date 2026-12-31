from dataclasses import replace

import pytest

from psim_core.binding.trial_binding import TrialBinding, TrialStep
from psim_core.model.vocabulary import BindingMethod, BindingState

BOUND = TrialStep(
    name="main/s1",
    state=BindingState.BOUND,
    method=BindingMethod.TYPED,
    reason=None,
    is_optional=False,
    is_named=True,
    is_anchor=False,
)
ANCHOR = replace(BOUND, is_anchor=True)
MISSING = replace(
    BOUND,
    state=BindingState.NO_PACKET,
    method=BindingMethod.NONE,
    reason="not_found",
)
# The network left the step out, so nobody named a message.
ABSENT = replace(MISSING, is_named=False)


def _try(*steps: TrialStep) -> TrialBinding:
    return TrialBinding.from_steps(steps)


def test_given_each_step_bound_when_tried_then_passes() -> None:
    assert _try(ANCHOR, BOUND).is_passed


@pytest.mark.parametrize(
    ("bound", "missing", "is_passed"), [(9, 1, True), (8, 1, False)]
)
def test_given_missing_steps_when_tried_then_limit_is_90_percent(
    bound: int,
    missing: int,
    is_passed: bool,  # noqa: FBT001 - a value of the table
) -> None:
    trial = _try(ANCHOR, *[BOUND] * (bound - 1), *[MISSING] * missing)

    assert trial.is_passed is is_passed


def test_given_missing_anchor_when_tried_then_fails_above_90_percent() -> None:
    trial = _try(ANCHOR, *[BOUND] * 98, replace(MISSING, is_anchor=True))

    assert not trial.is_passed


def test_given_no_anchor_when_tried_then_fails() -> None:
    assert not _try(BOUND).is_passed


def test_given_optional_step_without_message_when_tried_then_untested() -> None:
    step = replace(ABSENT, is_optional=True)

    trial = _try(ANCHOR, step)

    assert trial.is_passed
    assert trial.counted == [ANCHOR]
    assert trial.untested == [step]


def test_given_optional_step_that_person_named_when_unbound_then_missing() -> (
    None
):
    step = replace(MISSING, is_optional=True)

    trial = _try(ANCHOR, step)

    assert trial.missing == [step]
    assert not trial.untested
    assert not trial.is_passed


def test_given_mandatory_step_without_message_when_tried_then_missing() -> None:
    assert _try(ANCHOR, ABSENT).missing == [ABSENT]


@pytest.mark.parametrize(
    "reason", ["not_observable:Uu", "interface_missing:N4", "same_node"]
)
def test_given_step_that_trace_cannot_show_when_tried_then_not_counted(
    reason: str,
) -> None:
    trial = _try(ANCHOR, replace(ABSENT, reason=reason))

    assert trial.counted == [ANCHOR]


def test_given_named_step_on_wrong_interface_when_tried_then_missing() -> None:
    step = replace(MISSING, reason="interface_missing:N4")

    assert _try(ANCHOR, step).missing == [step]


def test_given_wrong_values_of_where_when_tried_then_not_bound() -> None:
    step = replace(BOUND, method=BindingMethod.TYPED_WEAK)

    assert _try(ANCHOR, step).missing == [step]


def test_given_ciphered_message_when_tried_then_not_bound() -> None:
    step = replace(BOUND, state=BindingState.CIPHERED)

    assert _try(ANCHOR, step).missing == [step]
