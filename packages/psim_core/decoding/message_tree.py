"""The part of a message detail that comes from the dissector (C.4.4).

The head line of the popup needs the Message Index, so another step adds it.
"""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import Any

from psim_core.decoding.dissection_tree import (
    DissectionNode,
    SplitPDU,
    split_frame,
)
from psim_core.model.dissection_rules import DissectionRules
from psim_core.model.message_detail import (
    DataSource,
    DetailNode,
    NodeQuality,
    PDURange,
)
from psim_core.model.vocabulary import DecodeQuality


@dataclass(frozen=True, slots=True)
class DissectedFrame:
    """The answer of the dissector for one frame."""

    number: int
    layers: tuple[DissectionNode, ...]
    # The frame is number 0. The others are joined or decoded bytes.
    sources: tuple[DataSource, ...]
    # Why there is no answer. The other frames can still have one.
    error: str | None = None


@dataclass(frozen=True, slots=True)
class MessageTree:
    """The tree and the bytes of one PDU."""

    frame: int
    sub: int
    parent_sub: int | None
    protocol: str
    is_ciphered: bool
    decode_quality: DecodeQuality
    sources: tuple[DataSource, ...]
    pdu: PDURange
    # The layers below the PDU, without their fields.
    carrier: tuple[DetailNode, ...]
    tree: tuple[DetailNode, ...]


def build_message_trees(
    frame: DissectedFrame, rules: DissectionRules
) -> tuple[MessageTree, ...]:
    """Return one tree for each PDU, in the order of the sub index."""
    return tuple(
        _build_message_tree(frame, pdu)
        for pdu in split_frame(frame.layers, rules)
    )


def _build_message_tree(frame: DissectedFrame, pdu: SplitPDU) -> MessageTree:
    root = pdu.root
    is_complete = not any(
        node.quality in {NodeQuality.MALFORMED, NodeQuality.UNKNOWN}
        for node in pdu.own_nodes
    )
    # A remark of the dissector can stand beside the PDU.
    remarks = [
        node
        for node in pdu.own_nodes
        if node.quality is NodeQuality.MALFORMED and not _contains(root, node)
    ]
    return MessageTree(
        frame=frame.number,
        sub=pdu.sub,
        parent_sub=pdu.parent_sub,
        protocol=pdu.protocol,
        is_ciphered=pdu.is_ciphered,
        decode_quality=(
            DecodeQuality.FULL if is_complete else DecodeQuality.PARTIAL
        ),
        sources=frame.sources,
        pdu=PDURange(
            source=root.source,
            offset=root.offset or 0,
            length=root.length or 0,
        ),
        carrier=tuple(
            _build_detail_node(layer, with_children=False)
            for layer in pdu.carrier
        ),
        tree=tuple(
            _build_detail_node(node, with_children=True)
            for node in (root, *remarks)
        ),
    )


def _contains(root: DissectionNode, wanted: DissectionNode) -> bool:
    return any(node is wanted for node in _iterate_nodes([root]))


def _iterate_nodes(
    nodes: Sequence[DissectionNode],
) -> Iterator[DissectionNode]:
    for node in nodes:
        yield node
        yield from _iterate_nodes(node.children)


def _build_detail_node(
    node: DissectionNode, *, with_children: bool
) -> DetailNode:
    # A field of the contract without a value must stay out.
    optional: dict[str, Any] = {}
    if node.offset is not None:
        optional |= {"source": node.source, "offset": node.offset}
        optional["length"] = node.length or 0
    if with_children and node.children:
        optional["children"] = tuple(
            _build_detail_node(child, with_children=True)
            for child in node.children
        )
    return DetailNode(
        label=node.label,
        field=node.field or None,
        kind=node.kind,
        quality=node.quality,
        **optional,
    )
