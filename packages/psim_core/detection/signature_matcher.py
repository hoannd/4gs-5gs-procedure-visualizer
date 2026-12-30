"""Search for simple signatures in the timeline of a UE (SAD C.7.2)."""

from collections import Counter
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Final

from psim_core.detection.signature_set import (
    list_conditions,
    needs_state,
)
from psim_core.detection.ue_history import UEHistory, get_place
from psim_core.model import MessageRecord
from psim_core.model.durations import parse_duration
from psim_core.model.signature import (
    MessageCondition,
    NamedCondition,
    SimpleSignature,
)
from psim_core.model.vocabulary import ClosingReason

SUCCESS: Final = "success::normal"
_INCOMPLETE: Final = {
    ClosingReason.END: "incomplete::required-missing",
    ClosingReason.WINDOW: "incomplete::window",
    ClosingReason.TRACE_END: "incomplete::trace-end",
    ClosingReason.NEW_START: "incomplete::superseded",
}
# Some messages of a procedure come just after the one that ends it. S7 looks
# as far after the end (ADR-PSIM-046).
_TIME_AFTER_END: Final = 1_000_000_000


@dataclass(slots=True)
class Candidate:
    """Messages that met the conditions of a signature so far."""

    signature: SimpleSignature
    start: MessageRecord
    # Each message with the ref of its condition, in trace order.
    matches: list[tuple[str, MessageRecord]] = field(default_factory=list)
    # Expected messages that came just after the end.
    late: list[tuple[str, MessageRecord]] = field(default_factory=list)
    closed_by: ClosingReason = ClosingReason.TRACE_END
    # How many messages each ref needs.
    counts: Mapping[str | None, int] = field(init=False)

    def __post_init__(self) -> None:
        """Read the counts from the signature."""
        counts: dict[str | None, int] = {}
        for condition in list_conditions(self.signature):
            counts[condition.ref] = max(
                condition.count, counts.get(condition.ref, 1)
            )
        self.counts = counts

    @property
    def last(self) -> MessageRecord:
        """Return the message that ended the candidate, or its last match."""
        return self.matches[-1][1]

    @property
    def messages(self) -> list[tuple[str, MessageRecord]]:
        """Return all messages with their refs, in trace order."""
        return [*self.matches, *self.late]

    @property
    def refs(self) -> frozenset[str]:
        """Return the refs that have all their messages."""
        return self._list_complete(self.messages)

    @property
    def outcome(self) -> str:
        """Tell how the procedure went."""
        needed = {condition.ref for condition in self.signature.required}
        if (
            self.closed_by is ClosingReason.END
            and needed <= self._list_complete(self.matches)
        ):
            return SUCCESS
        return _INCOMPLETE[self.closed_by]

    def _list_complete(
        self, matches: Sequence[tuple[str, MessageRecord]]
    ) -> frozenset[str]:
        found = Counter(ref for ref, _ in matches)
        return frozenset(
            ref for ref, number in found.items() if number >= self.counts[ref]
        )


def find_candidates(
    signatures: Sequence[SimpleSignature], history: UEHistory
) -> list[Candidate]:
    """Return each run of the signatures in the messages of one UE.

    The history gets the states that these runs leave the UE in. The families
    that ask for a state come second, so they know what the others found.

    Args:
        signatures: Signatures that `SignatureSet` checked.
        history: The messages of the UE.
    """
    found = []
    for asks in (False, True):
        searches = [
            _Search(signature, history)
            for signature in signatures
            if needs_state(signature) is asks
        ]
        for record in history.records:
            if record.retrans_of is None and record.dup_of is None:
                for search in searches:
                    search.add(record)
        for search in searches:
            search.close(ClosingReason.TRACE_END)
            found += search.closed
    return found


class _Search:
    """At most one open candidate, because a UE runs a family once a time."""

    def __init__(self, signature: SimpleSignature, history: UEHistory) -> None:
        self.closed: list[Candidate] = []
        self._signature = signature
        self._conditions = list_conditions(signature)
        self._history = history
        self._window = parse_duration(signature.window or "0s")
        # These ends wait until nothing else can end the candidate.
        self._late_ends = [
            end for end in signature.end.any if end.fallback or end.last
        ]
        self._ends = [
            end for end in signature.end.any if end not in self._late_ends
        ]
        # The end is the last message of its kind, so the messages repeat.
        self._repeats = any(end.last for end in self._late_ends)
        self._open: Candidate | None = None
        # The candidate that ended last, while late messages can still come.
        self._ended: Candidate | None = None

    def close(self, reason: ClosingReason) -> None:
        candidate, self._open = self._open, None
        if candidate is None:
            return
        candidate.closed_by = reason
        self._ended = None
        if reason is not ClosingReason.END:
            self._use_late_end(candidate)
        if self._is_part_of_larger_family(candidate):
            return
        self.closed.append(candidate)
        if candidate.closed_by is ClosingReason.END:
            self._ended = candidate
        if candidate.outcome == SUCCESS:
            self._history.add_states(
                get_place(candidate.last), self._signature.ue_state_after or ()
            )

    def add(self, record: MessageRecord) -> None:
        if self._ended is not None and self._add_late(self._ended, record):
            return
        start = self._find_ref(self._signature.start.any, record, ())
        if self._open is not None:
            if record.ts > self._open.start.ts + self._window:
                self.close(ClosingReason.WINDOW)
            elif start in self._open.refs and not self._repeats:
                self.close(ClosingReason.NEW_START)
        if self._open is not None:
            ref = self._find_next_ref(self._open, record)
        else:
            ref = start
            if ref is not None:
                self._ended = None
                self._open = Candidate(self._signature, record)
        if self._open is not None and ref is not None:
            self._open.matches.append((ref, record))
            last = len(self._open.matches) - 1
            if any(self._ends_at(self._open, end, last) for end in self._ends):
                self.close(ClosingReason.END)

    def _add_late(self, candidate: Candidate, record: MessageRecord) -> bool:
        """Add an expected message that the candidate still waits for."""
        if record.ts > candidate.last.ts + _TIME_AFTER_END:
            return False
        complete = candidate.refs
        ref = self._find_ref(
            [c for c in self._signature.expected if c.ref not in complete],
            record,
            {name for name, _ in candidate.messages},
        )
        if ref is not None:
            candidate.late.append((ref, record))
        return ref is not None

    def _find_next_ref(
        self, candidate: Candidate, record: MessageRecord
    ) -> str | None:
        seen = {ref for ref, _ in candidate.matches}
        complete = candidate.refs
        # A condition without its messages comes first. After that, one more
        # message of the same kind joins the instance, such as one for a
        # second session.
        waiting = [c for c in self._conditions if c.ref not in complete]
        return self._find_ref(waiting, record, seen) or self._find_ref(
            self._conditions, record, seen
        )

    def _find_ref(
        self,
        conditions: Sequence[MessageCondition],
        record: MessageRecord,
        seen: Collection[str],
    ) -> str | None:
        for condition in conditions:
            if (
                condition.after is None or condition.after in seen
            ) and self._history.meets(condition, record):
                return condition.ref
        return None

    def _ends_at(
        self, candidate: Candidate, end: NamedCondition, number: int
    ) -> bool:
        """Tell whether the match with this number completes an end."""
        ref, record = candidate.matches[number]
        if ref != end.ref:
            return False
        seen = [name for name, _ in candidate.matches[:number]]
        return (
            seen.count(ref) + 1 >= candidate.counts[ref]
            and end.after in {None, *seen}
            and self._history.meets(end, record)
        )

    def _use_late_end(self, candidate: Candidate) -> None:
        """End the candidate at an earlier message, if a late end permits it.

        A `fallback` comes after the ends that are not one. After the chosen
        message, only the late messages belong to the procedure.
        """
        for end in sorted(self._late_ends, key=lambda item: item.fallback):
            numbers = [
                number
                for number in range(len(candidate.matches))
                if self._ends_at(candidate, end, number)
            ]
            if numbers:
                number = numbers[-1] if end.last else numbers[0]
                rest = candidate.matches[number + 1 :]
                del candidate.matches[number + 1 :]
                candidate.closed_by = ClosingReason.END
                for _, record in rest:
                    self._add_late(candidate, record)
                return

    def _is_part_of_larger_family(self, candidate: Candidate) -> bool:
        # The message of the larger family can come before the first message
        # of this family, so look back as far as one window.
        return any(
            self._history.meets(condition, record)
            for record in self._history.list_between(
                candidate.start.ts - self._window, candidate.last.ts
            )
            for condition in self._signature.exclude
        )
