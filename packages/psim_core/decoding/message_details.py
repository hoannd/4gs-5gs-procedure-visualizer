"""Join the tree of a message with its line of the index (C.4.4)."""

from collections.abc import Mapping, Sequence
from typing import Any

from psim_core.decoding.data_sources import list_text_bodies, move_sources
from psim_core.decoding.message_tree import DissectedFrame, MessageTree
from psim_core.model.dissection_rules import TextBodyRule
from psim_core.model.errors import ToolError
from psim_core.model.message_detail import (
    DataSource,
    DetailNode,
    FrameInfo,
    MessageDetail,
    MessageSummary,
)
from psim_core.model.message_record import MessageRecord


def build_message_detail(
    record: MessageRecord,
    frame: FrameInfo,
    trees: Mapping[tuple[int, int], MessageTree],
    text_bodies: Sequence[TextBodyRule] = (),
) -> MessageDetail:
    """Return the message detail of one record.

    Args:
        record: The line of the Message Index.
        frame: The frame of the message key.
        trees: The PDUs of that frame, and of the frame with the body, by
            frame and sub index.
        text_bodies: The nodes whose bytes are a text.

    Raises:
        ToolError: The two passes do not find the same PDUs.
    """
    try:
        main = trees[record.frame, record.sub]
        body = (
            None
            if record.body_frame is None
            else trees[record.body_frame, record.body_sub or 0]
        )
    except KeyError:
        raise ToolError(
            f"the Detail pass does not find the message {record.key}"
        ) from None
    sources, tree = _join_body(main, body)
    bodies = list_text_bodies(tree, text_bodies)
    # A field of the contract without a value must stay out.
    optional: dict[str, Any] = {"bodies": bodies} if bodies else {}
    return MessageDetail(
        schema_version=1,
        key=record.key,
        parent=record.parent_key,
        frame=frame,
        summary=MessageSummary(
            protocol=record.protocol,
            msg_type=record.msg_type,
            msg_name=record.msg_name or record.msg_type,
            interface=record.interface,
            src_node=record.src_node,
            dst_node=record.dst_node,
            src=_format_address(record.src_ip, record.src_port),
            dst=_format_address(record.dst_ip, record.dst_port),
        ),
        cipher_state=record.cipher_state,
        cipher_note=record.cipher_reason,
        decode_quality=record.decode_quality,
        flags=tuple(flag.value for flag in record.flags),
        sources=sources,
        pdu=main.pdu,
        carrier=main.carrier,
        tree=tree,
        **optional,
    )


def list_frames(records: Sequence[MessageRecord]) -> set[int]:
    """Return the frames that the details of some records need."""
    return {
        number
        for record in records
        for number in (record.frame, record.body_frame)
        if number is not None
    }


def check_frame(frame: DissectedFrame) -> DissectedFrame:
    """Return the frame.

    Raises:
        ToolError: The dissector gave no answer for it.
    """
    if frame.error is not None:
        raise ToolError(f"frame {frame.number} has no tree: {frame.error}")
    return frame


def _join_body(
    main: MessageTree, body: MessageTree | None
) -> tuple[tuple[DataSource, ...], tuple[DetailNode, ...]]:
    if body is None:
        return main.sources, main.tree
    if body.frame == main.frame:
        return main.sources, main.tree + body.tree
    # The sources of the other frame come after those of the first one.
    first = len(main.sources)
    sources = move_sources(body.sources, first, f"Frame {body.frame}")
    return main.sources + sources, main.tree + tuple(
        _move_source(node, first) for node in body.tree
    )


def _move_source(node: DetailNode, first: int) -> DetailNode:
    update: dict[str, object] = {}
    if node.source is not None:
        update["source"] = node.source + first
    if node.children is not None:
        update["children"] = tuple(
            _move_source(child, first) for child in node.children
        )
    return node.model_copy(update=update)


def _format_address(address: str | None, port: int | None) -> str | None:
    if address is None or port is None:
        return address
    return f"[{address}]:{port}" if ":" in address else f"{address}:{port}"
