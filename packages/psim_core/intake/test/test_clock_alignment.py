from psim_core.intake.clock_alignment import align_clocks
from psim_core.intake.ports.for_merging_captures import PacketMark
from psim_core.model.trace_reports import ClockSource


def _mark(**times: int) -> list[PacketMark]:
    return [PacketMark(ts, name.encode()) for name, ts in times.items()]


def test_given_noise_when_aligned_then_median_wins() -> None:
    clocks = align_clocks(
        {
            "a": _mark(p1=0, p2=10, p3=20, p4=30, p5=40),
            # The differences are 700, 701, 702, 703 and 9000.
            "b": _mark(p1=702, p2=711, p3=720, p4=733, p5=9040),
        },
        {},
    )

    assert clocks["b"].offset_ns == 702
    assert clocks["b"].common_packets == 5


def test_given_packet_sent_again_when_aligned_then_not_used() -> None:
    clocks = align_clocks(
        {
            "a": [*_mark(p1=0, p2=10), PacketMark(500, b"p1")],
            "b": _mark(p1=9999, p2=110),
        },
        {},
    )

    assert (clocks["b"].offset_ns, clocks["b"].common_packets) == (100, 1)


def test_given_no_direct_link_when_aligned_then_goes_over_third_point() -> None:
    clocks = align_clocks(
        {
            "a": _mark(p1=0),
            "b": _mark(q1=1300, q2=1310),
            "c": _mark(p1=1000, q1=1200, q2=1210),
        },
        {},
    )

    assert list(clocks) == ["a", "b", "c"]
    assert [clock.offset_ns for clock in clocks.values()] == [0, 1100, 1000]
    assert clocks["b"].compared_with == "c"


def test_given_no_common_packet_when_aligned_then_time_stays() -> None:
    clocks = align_clocks({"a": _mark(p1=0), "b": _mark(q1=9)}, {"a": 7})

    assert clocks["a"].source is ClockSource.DECLARED
    assert (clocks["b"].offset_ns, clocks["b"].source) == (
        0,
        ClockSource.UNKNOWN,
    )
