"""Follow the chain of hashes through the audit log (SAD G.1.4)."""

from collections.abc import Iterable
from enum import StrEnum
from typing import NamedTuple

from psim_core.model.audit import AuditAnchor, AuditEvent
from psim_core.model.errors import CanonicalJSONError


class BreakKind(StrEnum):
    """What is wrong at one place of the log."""

    CHANGED = "changed"
    MISSING = "missing"
    NOT_LINKED = "not_linked"
    ANCHOR = "anchor"


class ChainBreak(NamedTuple):
    """One place where the log is not what PSIM wrote."""

    seq: int
    kind: BreakKind

    def describe(self) -> str:
        """Return one line for a person."""
        match self.kind:
            case BreakKind.CHANGED:
                return f"event {self.seq} was changed"
            case BreakKind.MISSING:
                return f"events are missing before event {self.seq}"
            case BreakKind.NOT_LINKED:
                return (
                    f"event {self.seq} does not continue the event before it: "
                    "one of the two was written again"
                )
            case BreakKind.ANCHOR:
                return f"event {self.seq} is not the event of the anchor"


class ChainReport(NamedTuple):
    """Result of a walk through the whole log."""

    event_count: int
    # The last event, which the next anchor copies.
    last: AuditAnchor | None
    breaks: tuple[ChainBreak, ...]


def check_chain(
    events: Iterable[AuditEvent], anchor: AuditAnchor | None = None
) -> ChainReport:
    """Compare each event with its hash and with the event before it.

    Args:
        events: The whole log in the order of the numbers.
        anchor: An older end of the log, from a place outside PSIM. Only an
            anchor shows that the last events are missing, or that somebody
            wrote the whole chain again.
    """
    breaks: list[ChainBreak] = []
    count = 0
    last: AuditEvent | None = None
    # The hashes that the next event may name. Both, when one is wrong: a
    # change of one event must not show as a change of the next one.
    allowed: set[str | None] = {None}
    anchor_is_met = anchor is None
    for event in events:
        count += 1
        expected = _compute_hash(event)
        if event.seq != (1 if last is None else last.seq + 1):
            breaks.append(ChainBreak(event.seq, BreakKind.MISSING))
        elif expected == event.hash and event.prev_hash not in allowed:
            breaks.append(ChainBreak(event.seq, BreakKind.NOT_LINKED))
        if expected != event.hash:
            breaks.append(ChainBreak(event.seq, BreakKind.CHANGED))
        if anchor is not None and event.seq == anchor.seq:
            anchor_is_met = event.hash == anchor.hash
        allowed = {event.hash, expected}
        last = event
    if anchor is not None and not anchor_is_met:
        breaks.append(ChainBreak(anchor.seq, BreakKind.ANCHOR))
    return ChainReport(
        event_count=count,
        last=None if last is None else _build_anchor(last),
        breaks=tuple(breaks),
    )


def _compute_hash(event: AuditEvent) -> str | None:
    try:
        return event.compute_hash()
    except CanonicalJSONError:
        return None


def _build_anchor(event: AuditEvent) -> AuditAnchor:
    # Somebody can have changed the hash to a text of another form.
    return AuditAnchor.model_construct(seq=event.seq, hash=event.hash)
