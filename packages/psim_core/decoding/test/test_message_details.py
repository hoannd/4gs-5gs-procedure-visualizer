from typing import Any

import pytest

from psim_core.decoding.message_details import (
    build_message_detail,
    check_frame,
    list_frames,
)
from psim_core.decoding.message_tree import DissectedFrame, MessageTree
from psim_core.model import MessageRecord
from psim_core.model.errors import ToolError
from psim_core.model.message_detail import (
    DataSource,
    DetailNode,
    FrameInfo,
    PDURange,
)
from psim_core.model.vocabulary import DecodeQuality
from psim_core.test.sad_contract import load_json_example

FRAME = FrameInfo(number=7, ts=1, len=40, cap_len=40)


def _build_record(**changes: Any) -> MessageRecord:
    document = load_json_example("Z02", "sub")
    return MessageRecord.from_document(
        document | {"frame": 7, "sub": 0} | changes
    )


def _build_tree(frame: int, name: str) -> MessageTree:
    leaf = DetailNode(label="leaf", field=f"{name}.leaf", source=1)
    return MessageTree(
        frame=frame,
        sub=0,
        parent_sub=None,
        protocol=name,
        is_ciphered=False,
        decode_quality=DecodeQuality.FULL,
        pdu=PDURange(source=0, offset=0, length=4),
        sources=(
            DataSource(id=0, name="Frame", length=4, data=bytes(4)),
            DataSource(id=1, name="Body", length=2, data=bytes(2)),
        ),
        carrier=(),
        tree=(DetailNode(label=name, field=name, source=0, children=(leaf,)),),
    )


def test_given_message_when_joined_then_summary_from_record() -> None:
    record = _build_record(
        src_ip="2001:db8::1", src_port=80, dst_ip="192.0.2.1", dst_port=81
    )

    detail = build_message_detail(record, FRAME, {(7, 0): _build_tree(7, "a")})

    assert detail.key == "7.0"
    assert detail.summary.msg_type == record.msg_type
    assert detail.summary.src == "[2001:db8::1]:80"
    assert detail.summary.dst == "192.0.2.1:81"
    assert len(detail.sources) == 2


def test_given_body_in_other_frame_when_joined_then_its_bytes_follow() -> None:
    record = _build_record(body_frame=9, body_sub=0)
    trees = {(7, 0): _build_tree(7, "a"), (9, 0): _build_tree(9, "b")}

    detail = build_message_detail(record, FRAME, trees)

    assert [(s.id, s.name) for s in detail.sources] == [
        (0, "Frame"),
        (1, "Body"),
        (2, "Frame 9"),
        (3, "Body"),
    ]
    head, body = detail.tree
    assert (head.field, head.source) == ("a", 0)
    assert (body.field, body.source) == ("b", 2)
    assert [node.source for node in body.children or ()] == [3]
    assert list_frames([record]) == {7, 9}


def test_given_index_with_other_messages_when_joined_then_refused() -> None:
    with pytest.raises(ToolError, match=r"7\.0"):
        build_message_detail(_build_record(), FRAME, {})


def test_given_frame_without_answer_when_checked_then_refused() -> None:
    with pytest.raises(ToolError, match="frame 7 has no tree: too slow"):
        check_frame(DissectedFrame(7, (), (), error="too slow"))
