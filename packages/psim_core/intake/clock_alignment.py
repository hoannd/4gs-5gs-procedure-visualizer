"""Find how far the clock of each capture point is ahead (C.2.2).

A packet that two points captured has one true time, apart from its way
between them. So the median of the differences is the offset of one clock
against the other. Assumption AS-08 says that it is constant in a trace.
"""

from collections.abc import Iterable, Mapping
from itertools import product
from statistics import median_low
from typing import NamedTuple

from psim_core.intake.ports.for_merging_captures import PacketMark
from psim_core.model.trace_reports import ClockSource

type _Times = dict[bytes, int]


class PointClock(NamedTuple):
    """The clock of a capture point, and how S1 knows it."""

    # How far the clock is ahead.
    offset_ns: int
    source: ClockSource
    # Point with which an estimate compares, and the packets of both points.
    compared_with: str | None = None
    common_packets: int = 0


def align_clocks(
    marks: Mapping[str, Iterable[PacketMark]], declared: Mapping[str, int]
) -> dict[str, PointClock]:
    """Return the clock of each capture point, in the order of the points.

    A declared offset is a fact. Without one, the clock of the first point is
    the reference. Each other point is compared with the known point that has
    the most packets in common with it. This can go over a third point.
    """
    times = {point: _collect_times(items) for point, items in marks.items()}
    clocks = {
        point: PointClock(offset_ns=offset, source=ClockSource.DECLARED)
        for point, offset in declared.items()
    }
    waiting = [point for point in times if point not in clocks]
    if not clocks:
        clocks[waiting.pop(0)] = PointClock(
            offset_ns=0, source=ClockSource.REFERENCE
        )
    common = {
        (known, point): len(times[known].keys() & times[point].keys())
        for known, point in product(times, times)
        if known != point
    }
    while waiting:
        # `max` takes the first of two equal pairs, so the result is stable.
        known, point = max(
            ((k, p) for k in times if k in clocks for p in waiting),
            key=common.__getitem__,
        )
        count = common[known, point]
        if count:
            clocks[point] = PointClock(
                offset_ns=clocks[known].offset_ns
                + _estimate_offset(times[known], times[point]),
                source=ClockSource.ESTIMATED,
                compared_with=known,
                common_packets=count,
            )
        else:
            clocks[point] = PointClock(offset_ns=0, source=ClockSource.UNKNOWN)
        waiting.remove(point)
    return {point: clocks[point] for point in times}


def _estimate_offset(known: _Times, other: _Times) -> int:
    # The lower median is an integer that both points have measured.
    return median_low(
        other[identity] - known[identity]
        for identity in known.keys() & other.keys()
    )


def _collect_times(marks: Iterable[PacketMark]) -> _Times:
    """Return the time of each packet that the point has exactly once.

    Of two packets with one identity, nobody knows which one the other point
    has. It can be a packet that was sent again.
    """
    times: _Times = {}
    repeated: set[bytes] = set()
    for mark in marks:
        if mark.identity in times:
            repeated.add(mark.identity)
        times[mark.identity] = mark.ts_ns
    for identity in repeated:
        del times[identity]
    return times
