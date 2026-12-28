"""Binding of the steps of one screen to messages (SAD C.8.2).

This version has the phases 1, 2, 3 and 6. The phases 4 and 5 give a step a
message that nobody can read, and they arrive with R1.
"""

from collections.abc import Collection, Sequence
from dataclasses import dataclass
from typing import Final

from psim_core.binding.step_matcher import MatchStrength, StepMatcher
from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.scenario import BuiltScreen, MessageStep
from psim_core.model.vocabulary import (
    BindingMethod,
    BindingState,
    DecodeQuality,
)

# Table C8-2.
_CONFIDENCE: Final = {
    BindingMethod.ANCHOR: 1.0,
    BindingMethod.TYPED: 0.9,
    BindingMethod.TYPED_FIRST: 0.6,
    BindingMethod.TYPED_WEAK: 0.5,
    # The machine is sure that it did not find a message.
    BindingMethod.NONE: 1.0,
}
# Two capture points can have clocks that differ by this much (10 ms).
_CLOCK_TOLERANCE: Final = 10_000_000

type _Place = tuple[int, int, int]


@dataclass(frozen=True, slots=True)
class BoundStep:
    """Result for one step of kind `message`."""

    step: MessageStep
    method: BindingMethod
    messages: tuple[MessageRecord, ...] = ()
    alternatives: tuple[MessageRecord, ...] = ()
    reason: str | None = None

    @property
    def state(self) -> BindingState:
        """Return the state that fits the number of messages."""
        if not self.messages:
            return BindingState.NO_PACKET
        if len(self.messages) == 1:
            return BindingState.BOUND
        return BindingState.BOUND_MULTI

    @property
    def confidence(self) -> float:
        """Return the first confidence of the method."""
        return _CONFIDENCE[self.method]

    @property
    def decode_quality(self) -> DecodeQuality | None:
        """Return the lowest quality of the messages."""
        if not self.messages:
            return None
        if any(
            record.decode_quality is DecodeQuality.PARTIAL
            for record in self.messages
        ):
            return DecodeQuality.PARTIAL
        return DecodeQuality.FULL


class ScreenBinder:
    """Bind the steps of one screen, the sure ones first."""

    def __init__(
        self,
        screen: BuiltScreen,
        topology: TopologyMap,
        records: Sequence[MessageRecord],
        signed_keys: Collection[str],
        interfaces: Collection[str],
    ) -> None:
        """Take what the binder needs to know about the instance.

        Args:
            screen: The screen with its steps and its lifelines.
            topology: The nodes of the trace.
            records: The messages of the UE around the instance.
            signed_keys: The messages that met the signature.
            interfaces: Interfaces on which the trace has messages of the UE.
        """
        self._steps = [
            step for step in screen.steps if isinstance(step, MessageStep)
        ]
        self._matcher = StepMatcher(screen.lifelines, topology)
        self._records = sorted(records, key=_get_place)
        self._signed_keys = signed_keys
        self._interfaces = interfaces
        self._bound: dict[int, BoundStep] = {}
        self._used: set[str] = set()

    def bind(self) -> list[BoundStep]:
        """Return one result for each step, in the order of the screen."""
        self._assign_roles()
        self._bind_anchors()
        for number, step in enumerate(self._steps):
            if number not in self._bound:
                self._bind(number, self._fill(number, step))
        return [self._bound[number] for number in range(len(self._steps))]

    def _assign_roles(self) -> None:
        # The messages of the signature are the surest ones, so they come
        # before the other messages of the UE.
        ordered = sorted(
            self._records, key=lambda item: item.key not in self._signed_keys
        )
        for step in self._steps:
            record = next(iter(self._find(step, ordered)), None)
            if record is not None:
                self._matcher.assign(step, record)

    def _bind_anchors(self) -> None:
        signed = [r for r in self._records if r.key in self._signed_keys]
        for number, step in enumerate(self._steps):
            if step.match is None or step.match.multi:
                continue
            record = next(iter(self._find(step, signed)), None)
            if record is not None:
                self._bind(
                    number, BoundStep(step, BindingMethod.ANCHOR, (record,))
                )

    def _fill(self, number: int, step: MessageStep) -> BoundStep:
        if step.match is None:
            return _build_empty(step, f"not_observable:{step.interface}")
        records = [
            record
            for record in self._records
            if self._is_in_segment(number, step, record)
        ]
        found = self._find(step, records)
        if found and step.match.multi:
            is_signed = all(item.key in self._signed_keys for item in found)
            method = BindingMethod.ANCHOR if is_signed else BindingMethod.TYPED
            return BoundStep(step, method, tuple(found))
        if found:
            first, *others = found
            return BoundStep(
                step,
                BindingMethod.TYPED_FIRST if others else BindingMethod.TYPED,
                (first,),
                tuple(others),
            )
        weak = self._find(step, records, MatchStrength.WEAK)
        if weak:
            return BoundStep(
                step, BindingMethod.TYPED_WEAK, (weak[0],), tuple(weak[1:])
            )
        return _build_empty(step, self._explain_absence(step))

    def _explain_absence(self, step: MessageStep) -> str:
        # The codes of table E4-6.
        if self._matcher.is_inside_one_node(step):
            return "same_node"
        if step.interface not in self._interfaces:
            return f"interface_missing:{step.interface}"
        return "not_found"

    def _find(
        self,
        step: MessageStep,
        records: Sequence[MessageRecord],
        strength: MatchStrength = MatchStrength.STRONG,
    ) -> list[MessageRecord]:
        return [
            record
            for record in records
            if record.key not in self._used
            and self._matcher.match(step, record) is strength
        ]

    def _bind(self, number: int, result: BoundStep) -> None:
        self._bound[number] = result
        self._used.update(record.key for record in result.messages)

    def _is_in_segment(
        self, number: int, step: MessageStep, record: MessageRecord
    ) -> bool:
        """Tell whether the message is between the bound steps around it."""
        if record.key in self._signed_keys:
            # The signature already accepted the place of this message. A
            # spec can permit another order than the drawing.
            return True
        for other, bound in self._bound.items():
            if len(bound.messages) != 1 or (
                bound.step.match is not None and bound.step.match.multi
            ):
                # A step with several messages has no single place in time.
                continue
            anchor = bound.messages[0]
            if bound.step.interface == step.interface:
                is_after = _get_place(record) > _get_place(anchor)
                if is_after != (number > other):
                    return False
            elif number > other:
                if record.ts < anchor.ts - _CLOCK_TOLERANCE:
                    return False
            elif record.ts > anchor.ts + _CLOCK_TOLERANCE:
                return False
        return True


def _build_empty(step: MessageStep, reason: str) -> BoundStep:
    return BoundStep(step, BindingMethod.NONE, reason=reason)


def _get_place(record: MessageRecord) -> _Place:
    return record.ts, record.frame, record.sub
