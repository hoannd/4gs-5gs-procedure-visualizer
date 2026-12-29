from psim_adapters.wireshark.ip_fragments import find_orphans
from psim_adapters.wireshark.tshark_fields import FieldRow


def _row(offset: int, *, more: bool) -> FieldRow:
    # Each fragment has 80 bytes of data, so the next offset is 10 more.
    return {
        "ip.src": ("192.0.2.1",),
        "ip.dst": ("192.0.2.2",),
        "ip.proto": ("17",),
        "ip.id": ("0x0001",),
        "ip.frag_offset": (str(offset),),
        "ip.flags.mf": (str(more),),
        "ip.len": ("100",),
        "ip.hdr_len": ("20",),
    }


WHOLE = _row(0, more=False)
START, MIDDLE, END = (
    _row(0, more=True),
    _row(10, more=True),
    _row(20, more=False),
)


def test_given_all_fragments_when_searched_then_nothing_dropped() -> None:
    assert find_orphans([{}, WHOLE, START, MIDDLE, END]) == set()


def test_given_other_order_when_searched_then_nothing_dropped() -> None:
    assert find_orphans([END, MIDDLE, START]) == set()


def test_given_no_start_when_searched_then_the_rest_is_dropped() -> None:
    assert find_orphans([MIDDLE, END, {}]) == {1, 2}


def test_given_gap_when_searched_then_fragment_after_it_is_dropped() -> None:
    assert find_orphans([START, END]) == {2}


def test_given_number_used_again_when_searched_then_nearest_is_kept() -> None:
    # A user packet had the same number. Only its end is still in the file.
    rows = [END, *[{}] * 5, START, MIDDLE, END]

    assert find_orphans(rows) == {1}


def test_given_fragments_far_apart_when_searched_then_not_one_packet() -> None:
    rows = [START, *[{}] * 20_000, MIDDLE]

    assert find_orphans(rows) == {20_002}
