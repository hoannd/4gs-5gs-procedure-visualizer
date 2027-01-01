"""Trial binding: does the content of a variant fit a real trace (SAD G.3.4).

A person named the messages of the steps, so an error of the content cannot
hide itself: a step that fits no message still has its name.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Final

from psim_core.model.vocabulary import BindingMethod, BindingState

_BOUND_STATES: Final = (BindingState.BOUND, BindingState.BOUND_MULTI)
# Codes of table E4-6 for a step that this trace cannot show.
_NO_VIEW: Final = ("not_observable", "interface_missing", "same_node")
# At least 90 % of the steps that count.
_MIN_BOUND_PERCENT: Final = 90
_ALL_PERCENT: Final = 100


@dataclass(frozen=True, slots=True)
class TrialStep:
    """Result of S7 for one message step, and what a person says about it."""

    name: str
    state: BindingState
    method: BindingMethod
    reason: str | None
    is_optional: bool
    # A person named a message of the trace for the step.
    is_named: bool
    # The signature matched the message that the person named.
    is_anchor: bool

    @property
    def is_bound(self) -> bool:
        """Tell whether the step has a readable message that fits it.

        A weak binding breaks the values of `where`. Here that is an error of
        the content, not a message for a person to look at.
        """
        return (
            self.state in _BOUND_STATES
            and self.method is not BindingMethod.TYPED_WEAK
        )

    @property
    def counts(self) -> bool:
        """Tell whether the trace must have a message for the step.

        A network can leave out an optional step. So this step counts only
        when a person found its message (ADR-PSIM-093).
        """
        if self.is_named:
            return True
        code = (self.reason or "").partition(":")[0]
        return not self.is_optional and code not in _NO_VIEW


@dataclass(frozen=True, slots=True)
class TrialBinding:
    """Steps of one variant after S7 on one trace."""

    steps: tuple[TrialStep, ...]

    @classmethod
    def from_steps(cls, steps: Iterable[TrialStep]) -> TrialBinding:
        """Take the steps in the order of the variant."""
        return cls(tuple(steps))

    @property
    def counted(self) -> list[TrialStep]:
        """Return the steps that must have a message."""
        return [step for step in self.steps if step.counts]

    @property
    def anchors(self) -> list[TrialStep]:
        """Return the steps whose message the signature matched."""
        return [step for step in self.steps if step.is_anchor]

    @property
    def missing(self) -> list[TrialStep]:
        """Return the steps that must have a message and have none."""
        return [step for step in self.counted if not step.is_bound]

    @property
    def untested(self) -> list[TrialStep]:
        """Return the optional steps about which the trace says nothing."""
        return [
            step
            for step in self.steps
            if step.is_optional and not step.is_named and not step.is_bound
        ]

    @property
    def is_passed(self) -> bool:
        """Compare the steps with the two limits of the SAD."""
        count = len(self.counted)
        bound = count - len(self.missing)
        return (
            bool(self.anchors)
            and all(step.is_bound for step in self.anchors)
            and bound * _ALL_PERCENT >= count * _MIN_BOUND_PERCENT
        )
