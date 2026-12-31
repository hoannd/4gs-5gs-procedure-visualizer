"""Divide the tree of a frame into its PDUs (C.4.5).

The Index pass reads the tree from tshark, and the Detail pass from sharkd.
Both use `split_frame`, so a sub index means the same PDU in both.
"""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace

from psim_core.model.dissection_rules import (
    CipheredHeader,
    DissectionRules,
    PDUProtocol,
)
from psim_core.model.message_detail import NodeKind, NodeQuality
from psim_core.model.nas_notes import NO_NOTES, CipheredReason, FrameNotes
from psim_core.model.vocabulary import DecodeQuality

CIPHERED_LABEL = "Ciphered message"


# Two nodes with equal content are still two places, so compare by identity.
@dataclass(frozen=True, slots=True, eq=False)
class DissectionNode:
    """One node of the tree that a dissector makes."""

    # The name of the field or of the protocol. A text line has none.
    field: str
    label: str
    children: tuple[DissectionNode, ...] = ()
    value: str | None = None
    kind: NodeKind = NodeKind.FIELD
    quality: NodeQuality = NodeQuality.OK
    # Place in the data source. A node without bytes has none.
    source: int = 0
    offset: int | None = None
    length: int | None = None


@dataclass(frozen=True, slots=True, eq=False)
class SplitPDU:
    """One PDU of a frame, with its place in the tree."""

    sub: int
    parent_sub: int | None
    protocol: str
    root: DissectionNode
    is_ciphered: bool
    is_malformed: bool
    # The layers before the PDU, such as the network and the transport.
    carrier: tuple[DissectionNode, ...]
    # The nodes of the PDU without those of the PDUs inside it.
    own_nodes: tuple[DissectionNode, ...]
    # Whether an information element has a number but no name.
    has_unknown_element: bool = False
    # Set only for a ciphered PDU.
    cipher_reason: CipheredReason | None = None

    @property
    def decode_quality(self) -> DecodeQuality:
        """Tell whether the dissector understood each node of the PDU."""
        is_complete = not self.has_unknown_element and not any(
            node.quality in {NodeQuality.MALFORMED, NodeQuality.UNKNOWN}
            for node in self.own_nodes
        )
        return DecodeQuality.FULL if is_complete else DecodeQuality.PARTIAL

    def list_values(self, field: str) -> tuple[str, ...]:
        """Return the values of a field that belong to this PDU."""
        return tuple(_iterate_values(self.own_nodes, field))

    def list_carrier_values(self, field: str) -> tuple[str, ...]:
        """Return the values of the last layer that has the field."""
        for layer in reversed(self.carrier):
            values = tuple(_iterate_values(_iterate_nodes(layer), field))
            if values:
                return values
        return ()


def split_frame(
    layers: Sequence[DissectionNode],
    rules: DissectionRules,
    notes: FrameNotes = NO_NOTES,
) -> tuple[SplitPDU, ...]:
    """Return the PDUs in the order of the tree, from outside to inside.

    Args:
        layers: The top nodes of the frame.
        rules: The protocols that have PDUs.
        notes: What S3 knows about the ciphered parts of the frame.
    """
    splitter = _Splitter(rules)
    # Why a ciphered part of each PDU is not readable.
    reasons: list[CipheredReason | None] = []
    # The number of layers with a PDU until now.
    place = 0
    for layer in layers:
        reason = notes.find_reason(place)
        layer = _drop_ciphered_content(  # noqa: PLW2901
            layer, rules, is_readable=reason is None
        )
        count = len(splitter.pdus)
        splitter.visit(layer, None)
        if len(splitter.pdus) > count:
            place += 1
            reasons += [reason] * (len(splitter.pdus) - count)
            continue
        if layer.quality is NodeQuality.MALFORMED and splitter.pdus:
            # The dissector of the last PDU stopped, and this is its remark.
            splitter.pdus[-1].own_nodes.append(layer)
        else:
            splitter.carrier.append(layer)
    return tuple(
        _close_pdu(sub, pdu, reasons[sub])
        for sub, pdu in enumerate(splitter.pdus)
    )


def explain_ciphered(reason: CipheredReason | None) -> CipheredReason:
    """Return the reason for a PDU whose header says "ciphered"."""
    # S3 changes the header of each message that it opens. So without a
    # reason, S3 did not see this one.
    return reason or CipheredReason.NO_CONTEXT


def _close_pdu(
    sub: int, pdu: _OpenPDU, reason: CipheredReason | None
) -> SplitPDU:
    is_ciphered = _is_ciphered(pdu)
    return SplitPDU(
        sub=sub,
        parent_sub=pdu.parent_sub,
        protocol=pdu.protocol.name,
        root=pdu.root,
        is_ciphered=is_ciphered,
        is_malformed=any(
            node.quality is NodeQuality.MALFORMED for node in pdu.own_nodes
        ),
        carrier=pdu.carrier,
        own_nodes=tuple(pdu.own_nodes),
        has_unknown_element=_has_unknown_element(pdu),
        cipher_reason=explain_ciphered(reason) if is_ciphered else None,
    )


class _OpenPDU:
    """A PDU while the splitter walks through it."""

    def __init__(
        self,
        parent_sub: int | None,
        protocol: PDUProtocol,
        root: DissectionNode,
        carrier: tuple[DissectionNode, ...],
    ) -> None:
        self.parent_sub = parent_sub
        self.protocol = protocol
        self.root = root
        self.carrier = carrier
        self.own_nodes: list[DissectionNode] = []
        self.has_message = False


class _Splitter:
    def __init__(self, rules: DissectionRules) -> None:
        self._rules = rules
        self.pdus: list[_OpenPDU] = []
        self.carrier: list[DissectionNode] = []

    def visit(self, node: DissectionNode, outer_sub: int | None) -> None:
        """Walk through a node that is inside the PDU `outer_sub`."""
        protocol = self._find_new_pdu(node, outer_sub)
        sub = outer_sub
        if protocol is not None:
            sub = len(self.pdus)
            self.pdus.append(
                _OpenPDU(outer_sub, protocol, node, tuple(self.carrier))
            )
        if sub is not None:
            pdu = self.pdus[sub]
            pdu.own_nodes.append(node)
            if node.field in pdu.protocol.message_fields:
                pdu.has_message = True
        for child in node.children:
            self.visit(child, sub)

    def _find_new_pdu(
        self, node: DissectionNode, outer_sub: int | None
    ) -> PDUProtocol | None:
        """Return the protocol if a PDU starts at the node."""
        if node.kind is NodeKind.PROTO:
            protocol = self._rules.find_protocol(node.field)
            if protocol is None or not _has_required_field(node, protocol):
                return None
            return protocol
        if outer_sub is None:
            return None
        outer = self.pdus[outer_sub]
        # The first message belongs to the layer itself.
        if outer.has_message and any(
            child.field in outer.protocol.nested_fields
            for child in node.children
        ):
            return outer.protocol
        return None


def _has_required_field(node: DissectionNode, protocol: PDUProtocol) -> bool:
    return protocol.required_field is None or any(
        item.field == protocol.required_field for item in _iterate_nodes(node)
    )


def _is_ciphered(pdu: _OpenPDU) -> bool:
    ciphered = pdu.protocol.ciphered
    if ciphered is None:
        return False
    # The content of a container has no header that a person can read.
    if pdu.root.quality is NodeQuality.CIPHERED:
        return True
    # The outer header comes first. A second one is of the plain message.
    header = next(_iterate_values(pdu.own_nodes, ciphered.header_field), None)
    return header in ciphered.values


def _has_unknown_element(pdu: _OpenPDU) -> bool:
    unknown = pdu.protocol.unknown
    return unknown is not None and unknown.are_in(
        lambda field: _iterate_values(pdu.own_nodes, field)
    )


def _drop_ciphered_content(
    node: DissectionNode,
    rules: DissectionRules,
    *,
    is_readable: bool,
    outer: str | None = None,
) -> DissectionNode:
    """Put one node in the place of content that the dissector guessed.

    Args:
        node: A layer, or a node inside it.
        rules: The protocols that have PDUs.
        is_readable: Whether a container in the layer has clear text.
        outer: The protocol of the PDU around the node.
    """
    protocol = (
        rules.find_protocol(node.field) if node.kind is NodeKind.PROTO else None
    )
    children = node.children
    if (
        protocol is not None
        and protocol.ciphered is not None
        and protocol.ciphered.guards_inner_layer
        and protocol.name == outer
        and not is_readable
    ):
        # The layer stays, so the message keeps its place in the frame.
        return replace(
            node,
            label=CIPHERED_LABEL,
            children=(),
            quality=NodeQuality.CIPHERED,
        )
    if protocol is not None and protocol.ciphered is not None:
        if protocol.ciphered.drop_content:
            children = _cut_after_header(node, protocol.ciphered)
        children = _mark_ciphered_content(children, protocol.ciphered)
    children = tuple(
        _drop_ciphered_content(
            child,
            rules,
            is_readable=is_readable,
            outer=outer if protocol is None else protocol.name,
        )
        for child in children
    )
    # Two nodes are equal only when they are the same object.
    return (
        node if children == node.children else replace(node, children=children)
    )


def _cut_after_header(
    node: DissectionNode, ciphered: CipheredHeader
) -> tuple[DissectionNode, ...]:
    for index, child in enumerate(node.children):
        header = next(
            _iterate_values(_iterate_nodes(child), ciphered.header_field), None
        )
        if header is None:
            continue
        rest = node.children[index + 1 :]
        if header not in ciphered.values or not rest:
            return node.children
        return (*node.children[: index + 1], _build_ciphered_node(node, rest))
    return node.children


def _mark_ciphered_content(
    nodes: tuple[DissectionNode, ...], ciphered: CipheredHeader
) -> tuple[DissectionNode, ...]:
    """Say which bytes nobody can read, when the dissector has a node."""
    if ciphered.content_field is None or all(
        node.field != ciphered.content_field for node in nodes
    ):
        return nodes
    return tuple(
        replace(node, quality=NodeQuality.CIPHERED)
        if node.field == ciphered.content_field
        else node
        for node in nodes
    )


def _build_ciphered_node(
    node: DissectionNode, dropped: Sequence[DissectionNode]
) -> DissectionNode:
    offset = dropped[0].offset
    length = None
    if not (offset is None or node.offset is None or node.length is None):
        length = node.offset + node.length - offset
    return DissectionNode(
        field="",
        label=CIPHERED_LABEL,
        quality=NodeQuality.CIPHERED,
        source=node.source,
        offset=offset,
        length=length,
    )


def _iterate_nodes(node: DissectionNode) -> Iterator[DissectionNode]:
    yield node
    for child in node.children:
        yield from _iterate_nodes(child)


def _iterate_values(
    nodes: Sequence[DissectionNode] | Iterator[DissectionNode], field: str
) -> Iterator[str]:
    for node in nodes:
        if node.field == field and node.value is not None:
            yield node.value
