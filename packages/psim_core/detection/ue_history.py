"""What happened to one UE around a message (table Z2-6 of the SAD)."""

from bisect import bisect_left, bisect_right, insort
from collections.abc import Collection, Iterable, Mapping, Sequence
from typing import Final

from psim_core.model import MessageRecord
from psim_core.model.durations import parse_duration
from psim_core.model.signature import (
    MessageCondition,
    NeighbourMessage,
    PriorMessage,
    TrackedState,
)

type Place = tuple[int, int, int]

# A UE has one state of each pair at a time.
OPPOSITES: Final[Mapping[TrackedState, TrackedState]] = {
    "idle": "connected",
    "connected": "idle",
    "registered": "deregistered",
    "deregistered": "registered",
}


def get_place(record: MessageRecord) -> Place:
    """Return the place of a message in the order of the trace."""
    return record.ts, record.frame, record.sub


class UEHistory:
    """The messages of one UE, and the states that its procedures left."""

    def __init__(
        self,
        records: Iterable[MessageRecord],
        trace_start: int,
        trace_end: int,
    ) -> None:
        """Take the messages in any order.

        Args:
            records: The messages of the UE.
            trace_start: Time of the first message of the trace, of any UE.
            trace_end: Time of the last message of the trace, of any UE.
        """
        self.records: Sequence[MessageRecord] = sorted(records, key=get_place)
        self._by_key = {record.key: record for record in self.records}
        self._trace_start = trace_start
        self._places = [get_place(record) for record in self.records]
        self._trace_end = trace_end
        self._changes: list[tuple[Place, TrackedState]] = []

    def add_states(self, place: Place, states: Iterable[TrackedState]) -> None:
        """Note the states of the UE after the message at a place."""
        for state in states:
            insort(self._changes, (place, state), key=lambda item: item[0])

    def test_state(self, state: TrackedState, place: Place) -> bool | None:
        """Tell whether the UE was in a state just before a place.

        Returns:
            None when no procedure before this place tells it.
        """
        number = bisect_left(self._changes, place, key=lambda item: item[0])
        for _, known in reversed(self._changes[:number]):
            if known in {state, OPPOSITES[state]}:
                return known == state
        return None

    def list_between(self, first: int, last: int) -> Sequence[MessageRecord]:
        """Return the messages from one time to another, both included."""
        return self.records[
            bisect_left(self._places, (first,)) : bisect_right(
                self._places, last, key=lambda place: place[0]
            )
        ]

    def get_place_of(self, message_key: str) -> Place:
        """Return the place of a message of the UE."""
        return get_place(self._by_key[message_key])

    def is_inside(
        self, carriers: Collection[str] | None, record: MessageRecord
    ) -> bool:
        """Tell whether a message is directly inside one of these types.

        A protocol can repeat a whole message inside another one. The message
        around it then tells which of the two is the real one.
        """
        if carriers is None:
            return True
        parent = self._by_key.get(record.parent_key or "")
        return parent is not None and parent.msg_type in carriers

    def test_prior(self, prior: PriorMessage, place: Place) -> bool | None:
        """Tell whether a message came in the time before a place.

        Returns:
            None when the trace does not go back far enough to tell it.
        """
        first = place[0] - parse_duration(prior.before)
        if any(
            get_place(record) < place
            and record.msg_type == prior.msg_type
            and prior.interface in {None, record.interface}
            and record.meets(prior.where or {})
            for record in self.list_between(first, place[0])
        ):
            return True
        return False if self._trace_start <= first else None

    def meets(self, condition: MessageCondition, record: MessageRecord) -> bool:
        """Tell whether a message and its context fit a condition.

        The parts that need a candidate, such as `after`, are not tested here.
        """
        return (
            record.msg_type == condition.msg_type
            and condition.interface in {None, record.interface}
            and record.meets(condition.where or {})
            and self.is_inside(condition.inside, record)
            and self._meets_context(condition, record)
        )

    def _meets_context(
        self, condition: MessageCondition, record: MessageRecord
    ) -> bool:
        place = get_place(record)
        # A state that nobody knows does not refuse a message (Z.3.1).
        if (
            condition.ue_state is not None
            and self.test_state(condition.ue_state, place) is False
        ):
            return False
        prior, following = condition.without_prior, condition.without_next
        if prior is not None and any(
            get_place(other) < place and _is_neighbour(prior, other)
            for other in self.list_between(
                record.ts - parse_duration(prior.within), record.ts
            )
        ):
            return False
        if following is None:
            return True
        # After the end of the trace, silence proves nothing (C.7.9).
        limit = record.ts + parse_duration(following.within)
        return limit <= self._trace_end and not any(
            get_place(other) > place and _is_neighbour(following, other)
            for other in self.list_between(record.ts, limit)
        )


def _is_neighbour(neighbour: NeighbourMessage, record: MessageRecord) -> bool:
    if neighbour.msg_type is not None:
        return record.msg_type == neighbour.msg_type
    return record.protocol == neighbour.protocol
