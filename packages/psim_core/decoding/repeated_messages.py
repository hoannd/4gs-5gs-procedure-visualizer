"""Mark the messages that a trace has more than once (table C5-2).

A copy is one packet at a second capture point. A message that the sender
sent again is a new packet, with the same transaction.
"""

from collections import OrderedDict
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, field
from typing import Final, NamedTuple

from psim_core.model.identifiers import format_message_key
from psim_core.model.message_record import MessageRecord, Transport

_SECOND: Final = 10**9
# The two capture points see one packet at almost the same time, but their
# clocks can differ.
_COPY_WINDOW: Final = 1 * _SECOND
# After this time without the message, its number can belong to a new one.
_REPEAT_WINDOW: Final = 30 * _SECOND

# What two sendings of one message have in common.
type _Identity = tuple[object, ...]


class FrameCopy(NamedTuple):
    """The same packet at another capture point."""

    frame: int
    ts: int
    capture_point: int


# Returns the copies of a frame, one for each other point.
type _FindCopies = Callable[[int], Sequence[FrameCopy]]


@dataclass(slots=True)
class _Sending:
    """One packet with a message, and the points that saw it."""

    record: MessageRecord
    points: set[int | None]


@dataclass(slots=True)
class _Known:
    """The sendings of one message, with the last one at the end."""

    sendings: list[_Sending] = field(default_factory=list)
    # The first record at each capture point.
    first: dict[int | None, MessageRecord] = field(default_factory=dict)
    ts: int = 0


class _Mark(NamedTuple):
    """The field to set, and where the first record is."""

    field: str
    frame: int
    # From the sub index of a record to that of the first one. The messages
    # inside have the same distance.
    distance: int


def mark_repeated_messages(
    records: Iterable[MessageRecord],
) -> Iterator[MessageRecord]:
    """Set `dup_of` of the copies in UDP, and `retrans_of` in all protocols.

    A decoder drops a copy in SCTP and TCP, because these have numbers of
    their own. `add_frame_copies` brings such copies back.

    Args:
        records: The records of each connection in the order of the trace. A
            message inside another one comes after it.
    """
    known: OrderedDict[_Identity, _Known] = OrderedDict()
    marks: dict[int, _Mark] = {}
    frame = 0
    for record in records:
        if record.frame != frame:
            frame, marks = record.frame, {}
        if record.parent_sub is not None:
            # It repeats if the message around it does.
            mark = (
                marks.get(record.parent_sub)
                if record.parent_frame is None
                else None
            )
        else:
            _drop_old(known, record.ts)
            mark = _find_mark(record, known)
        if mark is None:
            yield record
            continue
        marks[record.sub] = mark
        yield record.model_copy(
            update={
                mark.field: format_message_key(
                    mark.frame, record.sub + mark.distance
                )
            }
        )


def add_frame_copies(
    records: Iterable[MessageRecord], find_copies: _FindCopies
) -> Iterator[MessageRecord]:
    """Add a record for each copy of a message in SCTP or TCP.

    The decoder reads the message in the first packet only, so the record of
    a copy has the content of the original.

    Args:
        records: Records with their final marks.
        find_copies: Returns the copies of a frame, one for each other
            capture point.
    """
    for record in records:
        yield record
        for copy in find_copies(record.frame):
            yield _build_copy(record, copy, find_copies)


def _drop_old(known: OrderedDict[_Identity, _Known], ts: int) -> None:
    """Forget what is too far away. The next part of a trace starts again."""
    while known:
        identity = next(iter(known))
        if abs(ts - known[identity].ts) <= _REPEAT_WINDOW:
            return
        del known[identity]


def _find_mark(
    record: MessageRecord, known: OrderedDict[_Identity, _Known]
) -> _Mark | None:
    """Compare a message with the earlier ones, and remember it."""
    is_udp = record.transport is Transport.UDP
    if record.txn is None and not is_udp:
        return None
    identity = _get_identity(record)
    message = known.setdefault(identity, _Known())
    known.move_to_end(identity)
    message.ts = record.ts
    # In SCTP and TCP, a record is never a copy. So all points are one.
    point = record.capture_point if is_udp else None
    original = _find_original(record, message, point)
    if original is not None:
        original.points.add(point)
        message.first.setdefault(point, original.record)
        return _build_mark("dup_of", record, original.record)
    message.sendings.append(_Sending(record, {point}))
    first = message.first.setdefault(point, record)
    # Without a transaction, nobody knows whether it is the same message.
    if record.txn is None or first is record:
        return None
    return _build_mark("retrans_of", record, first)


def _find_original(
    record: MessageRecord, message: _Known, point: int | None
) -> _Sending | None:
    """Return the packet that this record is a copy of."""
    message.sendings = [
        sending
        for sending in message.sendings
        if abs(record.ts - sending.record.ts) <= _COPY_WINDOW
    ]
    return next(
        (item for item in message.sendings if point not in item.points), None
    )


def _get_identity(record: MessageRecord) -> _Identity:
    return (
        record.transport,
        record.src_ip,
        record.src_port,
        record.dst_ip,
        record.dst_port,
        record.msg_type,
        record.msg_code,
        record.txn,
        # A node that started again can use the same number for another
        # message.
        record.ids,
        record.cause,
        tuple(sorted(record.attrs.items())),
    )


def _build_mark(
    name: str, record: MessageRecord, first: MessageRecord
) -> _Mark:
    return _Mark(name, first.frame, first.sub - record.sub)


def _build_copy(
    record: MessageRecord, copy: FrameCopy, find_copies: _FindCopies
) -> MessageRecord:
    def move(frame: int | None) -> int | None:
        if frame is None:
            return None
        return next(
            (
                item.frame
                for item in find_copies(frame)
                if item.capture_point == copy.capture_point
            ),
            # The other point has the original, or did not see the packet.
            frame,
        )

    return record.model_copy(
        update={
            "frame": copy.frame,
            "ts": copy.ts,
            "capture_point": copy.capture_point,
            "parent_frame": move(record.parent_frame),
            "body_frame": move(record.body_frame),
            "dup_of": record.key,
            "retrans_of": None,
        }
    )
