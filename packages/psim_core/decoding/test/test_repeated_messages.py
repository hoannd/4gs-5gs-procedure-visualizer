"""Test the marks of copies and of messages that were sent again."""

from collections.abc import Iterable, Sequence
from typing import Any

import pytest

from psim_core.decoding.repeated_messages import (
    FrameCopy,
    add_frame_copies,
    mark_repeated_messages,
)
from psim_core.model import MessageRecord
from psim_core.test.signalling_samples import build_message


def _build(
    frame: int, at: float, point: int | None = 0, **changes: Any
) -> MessageRecord:
    changes = {"kind": "request", "txn": "7"} | changes
    if point is not None:
        changes["capture_point"] = point
    return build_message(frame, "core.Request", at=at, **changes)


def _mark(
    records: Iterable[MessageRecord],
) -> dict[str, tuple[str | None, str | None]]:
    """Return `dup_of` and `retrans_of` of the records that have one."""
    return {
        record.key: (record.dup_of, record.retrans_of)
        for record in mark_repeated_messages(records)
        if record.dup_of or record.retrans_of
    }


def test_given_two_points_when_marked_then_later_one_is_the_copy() -> None:
    records = [_build(1, 1), _build(2, 1.0004, 1), _build(3, 1.0005, 2)]

    assert _mark(records) == {"2.0": ("1.0", None), "3.0": ("1.0", None)}


def test_given_message_sent_again_when_marked_then_first_one_is_named() -> None:
    records = [_build(1, 1), _build(2, 3), _build(3, 9)]

    assert _mark(records) == {"2.0": (None, "1.0"), "3.0": (None, "1.0")}


def test_given_both_when_marked_then_each_copy_has_its_own_original() -> None:
    # The other point is the first one that sees the first packet.
    records = [
        _build(1, 1, 1),
        _build(2, 1.0001, 0),
        _build(3, 4, 0),
        _build(4, 4.0001, 1),
    ]

    assert _mark(records) == {
        "2.0": ("1.0", None),
        "3.0": (None, "1.0"),
        "4.0": ("3.0", None),
    }


def test_given_fast_repeats_when_marked_then_copies_go_in_order() -> None:
    records = [
        _build(1, 1),
        _build(2, 1.1),
        _build(3, 1.2, 1),
        _build(4, 1.3, 1),
    ]

    assert _mark(records) == {
        "2.0": (None, "1.0"),
        "3.0": ("1.0", None),
        "4.0": ("2.0", None),
    }


@pytest.mark.parametrize(
    "second",
    [
        pytest.param(_build(2, 1.1, txn="8"), id="other_transaction"),
        pytest.param(_build(2, 1.1, src_port=9), id="other_port"),
        pytest.param(
            _build(2, 1.1, ids=[{"kind": "link", "value": "7"}]),
            id="other_identifier",
        ),
        pytest.param(_build(2, 1.1, attrs={"a": "b"}), id="other_content"),
        pytest.param(_build(2, 32), id="number_used_again_later"),
        pytest.param(_build(2, 3, 1), id="other_point_much_later"),
    ],
)
def test_given_another_message_when_marked_then_no_mark(
    second: MessageRecord,
) -> None:
    assert _mark([_build(1, 1), second]) == {}


def test_given_no_transaction_when_marked_then_copy_but_no_repeat() -> None:
    records = [
        _build(1, 1, txn=None),
        _build(2, 1.001, 1, txn=None),
        _build(3, 1.5, txn=None),
    ]

    assert _mark(records) == {"2.0": ("1.0", None)}


@pytest.mark.parametrize("transport", ["sctp", "tcp"])
def test_given_decoder_that_drops_copies_when_marked_then_only_repeats(
    transport: str,
) -> None:
    records = [
        _build(1, 1, transport=transport),
        _build(2, 1.2, 1, transport=transport),
        _build(3, 1.3, transport=transport, txn=None),
        _build(4, 1.4, transport=transport, txn=None),
    ]

    assert _mark(records) == {"2.0": (None, "1.0")}


def test_given_message_inside_when_marked_then_it_follows_its_outer() -> None:
    records = [
        _build(1, 1),
        _build(1, 1, sub=1, parent_sub=0, txn=None),
        _build(1, 1, sub=2, parent_sub=1, txn=None),
        # The second packet has another message before it.
        _build(2, 2, txn="9"),
        _build(2, 2, sub=1),
        _build(2, 2, sub=2, parent_sub=1, txn=None),
        _build(2, 2, sub=3, parent_sub=2, txn=None),
        _build(3, 3, txn="3"),
        _build(3, 3, sub=1, parent_sub=0, txn=None),
    ]

    assert _mark(records) == {
        "2.1": (None, "1.0"),
        "2.2": (None, "1.1"),
        "2.3": (None, "1.2"),
    }


def test_given_parts_of_a_trace_when_marked_then_time_can_go_back() -> None:
    records = [_build(9, 100), _build(1, 1, txn="1"), _build(2, 2, txn="1")]

    assert _mark(records) == {"2.0": (None, "1.0")}


COPIES = {
    5: [FrameCopy(6, 600, 1)],
    # The other point was the first one that saw this packet.
    7: [FrameCopy(8, 800, 0)],
}


def _find(frame: int) -> Sequence[FrameCopy]:
    return COPIES.get(frame, ())


def test_given_copies_of_frames_when_added_then_content_is_the_same() -> None:
    record = _build(
        5, 1, transport="tcp", body_frame=7, body_sub=0, retrans_of="1.0"
    )
    inside = _build(7, 1, 1, sub=1, parent_sub=0, parent_frame=5)

    records = list(add_frame_copies([record, inside], _find))

    assert records == [
        record,
        record.model_copy(
            update={
                "frame": 6,
                "ts": 600,
                "capture_point": 1,
                # This point has the original of the body.
                "body_frame": 7,
                "dup_of": "5.0",
                "retrans_of": None,
            }
        ),
        inside,
        inside.model_copy(
            update={
                "frame": 8,
                "ts": 800,
                "capture_point": 0,
                "parent_frame": 5,
                "dup_of": "7.1",
            }
        ),
    ]
