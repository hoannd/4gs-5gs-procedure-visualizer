"""Binding of the steps of one variant to messages (SAD C.8.2).

The screens of a variant follow each other in time, so the binder looks at
their steps as one list. The phases go from the sure ones to the weak ones,
and no phase changes what a phase before it found.
"""

from collections.abc import Collection, Iterator, Sequence
from dataclasses import dataclass
from typing import Final, NamedTuple

from psim_core.binding.bound_step import BoundStep
from psim_core.binding.hidden_traffic import HiddenTraffic
from psim_core.binding.step_matcher import MatchStrength, StepMatcher
from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.evidence_pack import ROLE_CONFLICT, HiddenConnection
from psim_core.model.scenario import BuiltScreen, MessageStep
from psim_core.model.transactions import map_requests
from psim_core.model.vocabulary import BindingMethod, CipherState

# Two capture points can have clocks that differ by this much (10 ms).
_CLOCK_TOLERANCE: Final = 10_000_000
# The code of table E4-6 that leaves the step to a person.
_NOT_ASSIGNED: Final = "ciphered_not_assigned"

type _Place = tuple[int, int, int]


class _PlacedStep(NamedTuple):
    screen: str
    step: MessageStep


class _Gap(NamedTuple):
    """Steps of one interface between the same two bound steps."""

    interface: str
    before: int
    after: int


@dataclass(frozen=True, slots=True)
class TraceEvidence:
    """What the trace has about the instance."""

    topology: TopologyMap
    # The messages of the UE around the instance.
    records: Sequence[MessageRecord]
    # The messages that met the signature.
    signed_keys: Collection[str]
    # Interfaces on which the trace has messages of the UE.
    interfaces: Collection[str]
    hidden_traffic: Sequence[HiddenTraffic] = ()


class VariantBinder:
    """Bind the steps of all screens of one variant."""

    def __init__(
        self, screens: Sequence[BuiltScreen], evidence: TraceEvidence
    ) -> None:
        """Take the screens in their order, and the evidence."""
        self._steps = [
            _PlacedStep(screen.key, step)
            for screen in screens
            for step in screen.steps
            if isinstance(step, MessageStep)
        ]
        self._matcher = StepMatcher(
            [line for screen in screens for line in screen.lifelines],
            evidence.topology,
            evidence.records,
        )
        self._evidence = evidence
        self._records = sorted(evidence.records, key=_get_place)
        self._requests = map_requests(self._records)
        self._signed = [
            record
            for record in self._records
            if record.key in evidence.signed_keys
        ]
        by_key = {record.key: record for record in self._records}
        # A ciphered part of a readable message is no message of its own.
        self._ciphered = [
            record
            for record in self._records
            if record.cipher_state is CipherState.CIPHERED
            and (
                (parent := by_key.get(record.parent_key or "")) is None
                or parent.interface != record.interface
            )
        ]
        self._bound: dict[int, BoundStep] = {}
        self._used: set[str] = set()
        # Steps with an answer that came after a later step of the drawing.
        self._late: set[int] = set()

    def bind(self) -> list[BoundStep]:
        """Return one result for each step, in the order of the variant."""
        self._assign_roles()
        self._bind_anchors()
        # An optional step can have the same message as another step. The
        # network always sends the message of the other one, so that is first.
        for number in sorted(self._list_open(), key=self._is_optional):
            self._bind_by_type(number)
        self._late = {n for n in self._bound if self._is_late_answer(n)}
        while found := self._find_positions():
            for number, record in found.items():
                self._bind(
                    number,
                    BindingMethod.POSITIONAL,
                    (record,),
                    reason=record.cipher_reason,
                )
        for number in self._list_open():
            self._bind_by_window(number)
        for number in self._list_open():
            self._bind_nothing(number)
        return [self._bound[number] for number in range(len(self._steps))]

    # Phase 1

    def _assign_roles(self) -> None:
        # The messages of the signature are the surest ones, so they come
        # before the other messages of the UE.
        ordered = sorted(
            self._records,
            key=lambda item: item.key not in self._evidence.signed_keys,
        )
        for _, step in self._steps:
            record = next(iter(self._find(step, ordered)), None)
            if record is not None:
                self._matcher.assign(step, record)

    # Phase 2

    def _bind_anchors(self) -> None:
        for number, (_, step) in enumerate(self._steps):
            if step.match is None or step.match.multi:
                continue
            record = next(iter(self._find(step, self._signed)), None)
            if record is not None:
                self._bind(number, BindingMethod.ANCHOR, (record,))

    # Phase 3

    def _bind_by_type(self, number: int) -> None:
        step = self._steps[number].step
        if step.match is None:
            return
        answer = self._find_answer(number)
        if answer is not None:
            self._bind(number, BindingMethod.TYPED, (answer,))
            return
        records = [
            record
            for record in self._records
            if self._is_in_segment(number, record)
        ]
        found = self._find(step, records)
        if found and step.match.multi:
            is_signed = all(
                item.key in self._evidence.signed_keys for item in found
            )
            method = BindingMethod.ANCHOR if is_signed else BindingMethod.TYPED
            self._bind(number, method, tuple(found))
            return
        if found:
            first, *others = found
            method = (
                BindingMethod.TYPED_FIRST if others else BindingMethod.TYPED
            )
            self._bind(number, method, (first,), tuple(others))
            return
        strangers = self._find_strangers(step, records)
        if strangers:
            # Two steps give two nodes to one lifeline. A person decides.
            lifeline = self._matcher.find_conflict(step, strangers[0])
            self._bind(
                number,
                BindingMethod.NONE,
                alternatives=strangers,
                reason=f"{ROLE_CONFLICT}{lifeline}",
            )
            return
        weak = self._find(step, records, MatchStrength.WEAK)
        if weak:
            self._bind(
                number, BindingMethod.TYPED_WEAK, (weak[0],), tuple(weak[1:])
            )

    def _find_answer(self, number: int) -> MessageRecord | None:
        """Return the answer to the request of a step before this one.

        The transaction is a surer sign than the time: a busy node can send
        its answer after the next messages of the drawing.
        """
        screen, step = self._steps[number]
        if step.match is None or step.match.multi:
            return None
        for record in self._find(step, self._records):
            request = self._requests.get(record.key)
            asked = next(
                (
                    other
                    for other, bound in self._bound.items()
                    if other < number
                    and bound.screen == screen
                    and request in bound.messages
                ),
                None,
            )
            # Of two steps with the same message, the first one gets it.
            if asked is not None and not any(
                self._steps[other].screen == screen
                and self._matcher.match(self._steps[other].step, record)
                is MatchStrength.STRONG
                for other in range(asked + 1, number)
            ):
                return record
        return None

    def _is_late_answer(self, number: int) -> bool:
        """Tell whether a later step of the drawing came before the answer."""
        messages = self._bound[number].messages
        if len(messages) != 1 or messages[0].key not in self._requests:
            return False
        return any(
            other > number
            and bound.screen == self._bound[number].screen
            and len(bound.messages) == 1
            and not _can_follow(messages[0], bound.messages[0])
            for other, bound in self._bound.items()
        )

    def _is_optional(self, number: int) -> bool:
        return bool(self._steps[number].step.optional)

    def _find_strangers(
        self, step: MessageStep, records: Sequence[MessageRecord]
    ) -> tuple[MessageRecord, ...]:
        """Return the messages that would fit if the roles were free.

        Only the time of the signature counts. Around it, a message can
        belong to another procedure of the UE.
        """
        if not self._signed:
            return ()
        first, last = _get_place(self._signed[0]), _get_place(self._signed[-1])
        return tuple(
            record
            for record in records
            if first <= _get_place(record) <= last
            and record.key not in self._used
            and self._matcher.match(step, record, use_roles=False)
            is MatchStrength.STRONG
        )

    def _is_in_segment(self, number: int, record: MessageRecord) -> bool:
        """Tell whether the message is between the bound steps around it."""
        if record.key in self._evidence.signed_keys:
            # The signature already accepted the place of this message. A
            # spec can permit another order than the drawing.
            return True
        for other in self._list_anchors(number):
            anchor = self._bound[other].messages[0]
            if number > other:
                # An answer can be late, so its request is the limit.
                anchor = self._requests.get(anchor.key, anchor)
            if self._steps[other].step.interface == record.interface:
                is_after = _get_place(record) > _get_place(anchor)
                if is_after != (number > other):
                    return False
            elif number > other:
                if record.ts < anchor.ts - _CLOCK_TOLERANCE:
                    return False
            elif record.ts > anchor.ts + _CLOCK_TOLERANCE:
                return False
        return True

    def _list_anchors(self, number: int) -> Iterator[int]:
        """Yield the bound steps whose place in time limits this step.

        Two screens can show work that a network does at the same time. So
        across screens, only the order on one interface is known.
        """
        screen, step = self._steps[number]
        for other, bound in sorted(self._bound.items()):
            if (
                other != number
                and other not in self._late
                # A step with several messages has no single place in time.
                and len(bound.messages) == 1
                and not (bound.step.match and bound.step.match.multi)
                and (
                    bound.screen == screen
                    or bound.step.interface == step.interface
                )
            ):
                yield other

    # Phase 4

    def _find_positions(self) -> dict[int, MessageRecord]:
        """Return the steps whose ciphered message is clear from its place.

        Each result makes the gaps around it smaller, so the caller asks
        again until nothing is new.
        """
        gaps: dict[_Gap, list[int]] = {}
        for number in self._list_open():
            gap = self._find_gap(number)
            if gap is not None:
                gaps.setdefault(gap, []).append(number)
        found = [
            dict(zip(numbers, records, strict=True))
            for gap, numbers in gaps.items()
            if len(records := self._list_ciphered(gap)) == len(numbers)
            and all(
                self._has_one_message(number)
                and self._matcher.joins(
                    self._steps[number].step, record.src_node, record.dst_node
                )
                for number, record in zip(numbers, records, strict=True)
            )
        ]
        # A NAS message and the message around it are in one frame, so two
        # gaps can want the same message. Then nobody knows whose it is.
        wanted = [item.key for group in found for item in group.values()]
        return {
            number: record
            for group in found
            if all(wanted.count(item.key) == 1 for item in group.values())
            for number, record in group.items()
        }

    def _has_one_message(self, number: int) -> bool:
        match = self._steps[number].step.match
        return match is not None and not match.multi

    def _find_gap(self, number: int) -> _Gap | None:
        anchors = list(self._list_anchors(number))
        before = [other for other in anchors if other < number]
        after = [other for other in anchors if other > number]
        if self._steps[number].step.match is None or not (before and after):
            return None
        return _Gap(self._steps[number].step.interface, max(before), min(after))

    def _list_ciphered(self, gap: _Gap) -> list[MessageRecord]:
        before, after = (
            self._bound[number].messages[0]
            for number in (gap.before, gap.after)
        )
        return [
            record
            for record in self._ciphered
            if record.interface == gap.interface
            and record.key not in self._used
            and _can_follow(before, record)
            and _can_follow(record, after)
        ]

    # Phase 5

    def _bind_by_window(self, number: int) -> None:
        step = self._steps[number].step
        if step.match is None:
            return
        found = [
            traffic
            for traffic in self._evidence.hidden_traffic
            if traffic.interface == step.interface
            and self._can_carry(traffic.connection, step)
        ]
        if found:
            self._bind(
                number,
                BindingMethod.WINDOW,
                reason=found[0].reason,
                connections=tuple(item.connection for item in found),
            )

    def _can_carry(
        self, connection: HiddenConnection, step: MessageStep
    ) -> bool:
        ends = (connection.client, connection.server)
        # Requests and responses share one connection.
        return self._matcher.joins(step, *ends) or self._matcher.joins(
            step, *reversed(ends)
        )

    # Phase 6

    def _bind_nothing(self, number: int) -> None:
        step = self._steps[number].step
        # The codes of table E4-6.
        alternatives: tuple[MessageRecord, ...] = ()
        if step.match is None:
            reason = f"not_observable:{step.interface}"
        elif alternatives := self._list_candidates(number):
            reason = _NOT_ASSIGNED
        elif self._matcher.is_inside_one_node(step):
            reason = "same_node"
        elif step.interface not in self._evidence.interfaces:
            reason = f"interface_missing:{step.interface}"
        else:
            reason = "not_found"
        self._bind(
            number,
            BindingMethod.NONE,
            alternatives=alternatives,
            reason=reason,
        )

    def _list_candidates(self, number: int) -> tuple[MessageRecord, ...]:
        """Return the ciphered messages that can belong to the step."""
        step = self._steps[number].step
        anchors = list(self._list_anchors(number))
        return tuple(
            record
            for record in self._ciphered
            if record.interface == step.interface
            and record.key not in self._used
            and self._matcher.joins(step, record.src_node, record.dst_node)
            and all(
                _can_follow(self._bound[other].messages[0], record)
                if other < number
                else _can_follow(record, self._bound[other].messages[0])
                for other in anchors
            )
        )

    def _list_open(self) -> list[int]:
        return [n for n in range(len(self._steps)) if n not in self._bound]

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

    def _bind(  # noqa: PLR0913, PLR0917 - the parts of a result
        self,
        number: int,
        method: BindingMethod,
        messages: tuple[MessageRecord, ...] = (),
        alternatives: tuple[MessageRecord, ...] = (),
        reason: str | None = None,
        connections: tuple[HiddenConnection, ...] = (),
    ) -> None:
        screen, step = self._steps[number]
        self._bound[number] = BoundStep(
            screen, step, method, messages, alternatives, reason, connections
        )
        self._used.update(record.key for record in messages)


def _get_place(record: MessageRecord) -> _Place:
    return record.ts, record.frame, record.sub


def _can_follow(first: MessageRecord, second: MessageRecord) -> bool:
    """Tell whether the second message can come after the first one."""
    if first.capture_point != second.capture_point:
        return second.ts >= first.ts - _CLOCK_TOLERANCE
    if first.frame == second.frame and first.interface != second.interface:
        # One is inside the other. A diagram can draw them in both orders.
        return True
    return _get_place(second) > _get_place(first)
