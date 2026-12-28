"""Search for one simple signature in the timeline of a UE (SAD C.7.2)."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Final

from psim_core.detection.signature_set import list_conditions
from psim_core.model import MessageRecord
from psim_core.model.durations import parse_duration
from psim_core.model.signature import MessageCondition, SimpleSignature
from psim_core.model.vocabulary import ClosingReason

SUCCESS: Final = "success::normal"
_INCOMPLETE: Final = {
    ClosingReason.END: "incomplete::required-missing",
    ClosingReason.WINDOW: "incomplete::window",
    ClosingReason.TRACE_END: "incomplete::trace-end",
    ClosingReason.NEW_START: "incomplete::superseded",
}


@dataclass(slots=True)
class Candidate:
    """Messages that met the conditions of a signature so far."""

    signature: SimpleSignature
    start: MessageRecord
    # Each message with the ref of its condition, in trace order.
    matches: list[tuple[str, MessageRecord]] = field(default_factory=list)
    closed_by: ClosingReason = ClosingReason.TRACE_END

    @property
    def last(self) -> MessageRecord:
        """Return the last message of the candidate."""
        return self.matches[-1][1]

    @property
    def refs(self) -> frozenset[str]:
        """Return the refs that have a message."""
        return frozenset(ref for ref, _ in self.matches)

    @property
    def outcome(self) -> str:
        """Tell how the procedure went."""
        needed = {condition.ref for condition in self.signature.required}
        if self.closed_by is ClosingReason.END and needed <= self.refs:
            return SUCCESS
        return _INCOMPLETE[self.closed_by]


def find_candidates(
    signature: SimpleSignature, records: Sequence[MessageRecord]
) -> list[Candidate]:
    """Return each run of the signature in the messages of one UE.

    Args:
        signature: A signature that `SignatureSet` checked.
        records: The messages of the UE in the order of time.
    """
    window = parse_duration(signature.window or "")
    search = _Search(signature, window)
    for record in records:
        if record.retrans_of is None and record.dup_of is None:
            search.add(record)
    search.close(ClosingReason.TRACE_END)
    return [
        candidate
        for candidate in search.closed
        if not _is_part_of_larger_family(candidate, records, window)
    ]


class _Search:
    """At most one open candidate, because a UE runs a family once a time."""

    def __init__(self, signature: SimpleSignature, window: int) -> None:
        self.closed: list[Candidate] = []
        self._signature = signature
        self._window = window
        self._ends = {condition.ref for condition in signature.end.any}
        self._open: Candidate | None = None

    def close(self, reason: ClosingReason) -> None:
        if self._open is not None:
            self._open.closed_by = reason
            self.closed.append(self._open)
        self._open = None

    def add(self, record: MessageRecord) -> None:
        start = _find_condition(self._signature.start.any, record, frozenset())
        if self._open is not None:
            if record.ts > self._open.start.ts + self._window:
                self.close(ClosingReason.WINDOW)
            elif start is not None and start in self._open.refs:
                self.close(ClosingReason.NEW_START)
        if self._open is not None:
            self._extend(self._open, record)
        elif start is not None:
            self._open = Candidate(self._signature, record, [(start, record)])

    def _extend(self, candidate: Candidate, record: MessageRecord) -> None:
        ref = _find_next_condition(self._signature, record, candidate.refs)
        if ref is not None:
            candidate.matches.append((ref, record))
            if ref in self._ends:
                self.close(ClosingReason.END)


def _find_next_condition(
    signature: SimpleSignature, record: MessageRecord, refs: frozenset[str]
) -> str | None:
    conditions = list_conditions(signature)
    # A condition without a message comes first. After that, one more message
    # of the same kind joins the instance, such as one for a second session.
    waiting = [item for item in conditions if item.ref not in refs]
    return _find_condition(waiting, record, refs) or _find_condition(
        conditions, record, refs
    )


def _find_condition(
    conditions: Sequence[MessageCondition],
    record: MessageRecord,
    refs: frozenset[str],
) -> str | None:
    for condition in conditions:
        if meets_condition(condition, record) and (
            condition.after is None or condition.after in refs
        ):
            return condition.ref
    return None


def meets_condition(condition: MessageCondition, record: MessageRecord) -> bool:
    """Tell whether a message has the type and the values of a condition."""
    return (
        record.msg_type == condition.msg_type
        and condition.interface in {None, record.interface}
        and record.meets(condition.where or {})
    )


def _is_part_of_larger_family(
    candidate: Candidate, records: Sequence[MessageRecord], window: int
) -> bool:
    # The message of the larger family can come before the first message of
    # this family, so look back as far as one window.
    first = candidate.start.ts - window
    return any(
        first <= record.ts <= candidate.last.ts
        and any(
            meets_condition(condition, record)
            for condition in candidate.signature.exclude
        )
        for record in records
    )
