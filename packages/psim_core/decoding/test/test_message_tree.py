from dataclasses import replace

import pytest

from psim_core.decoding.dissection_tree import DissectionNode
from psim_core.decoding.message_tree import (
    DissectedFrame,
    MessageTree,
    build_message_trees,
)
from psim_core.model.message_detail import (
    DataSource,
    DataSourceKind,
    NodeQuality,
)
from psim_core.model.vocabulary import DecodeQuality
from psim_core.test.dissection_samples import RULES, build_field, build_layer

FRAME = DataSource(
    id=0, name="Frame", kind=DataSourceKind.FRAME, length=30, data=bytes(30)
)


def _build(*layers: DissectionNode) -> tuple[MessageTree, ...]:
    return build_message_trees(DissectedFrame(7, layers, (FRAME,)), RULES)


def test_given_nested_message_when_built_then_own_tree_and_place() -> None:
    session = build_field("", "", build_field("inner.session", "7"), offset=25)
    inner = build_layer("inner", build_field("inner.main", "5"), session)

    trees = _build(
        build_layer("ip", build_field("ip.src", "192.0.2.1")),
        build_layer("link", build_field("link.type", "1"), inner),
    )

    assert [(tree.frame, tree.sub, tree.parent_sub) for tree in trees] == [
        (7, 0, None),
        (7, 1, 0),
        (7, 2, 1),
    ]
    assert (trees[2].pdu.offset, trees[2].pdu.length) == (25, 1)
    (root,) = trees[2].tree
    # A line of text has no field, and the example of Z.2.5 shows null.
    assert root.field is None
    assert [node.field for node in root.children or ()] == ["inner.session"]
    # The layers below are there, but closed.
    (layer,) = trees[2].carrier
    assert (layer.field, layer.children) == ("ip", None)


@pytest.mark.parametrize(
    ("quality", "expected"),
    [
        (NodeQuality.OK, DecodeQuality.FULL),
        (NodeQuality.CIPHERED, DecodeQuality.FULL),
        (NodeQuality.UNKNOWN, DecodeQuality.PARTIAL),
        (NodeQuality.MALFORMED, DecodeQuality.PARTIAL),
    ],
)
def test_given_node_quality_when_built_then_quality_of_message(
    quality: NodeQuality, expected: DecodeQuality
) -> None:
    node = replace(build_field("link.part", "1"), quality=quality)

    (tree,) = _build(build_layer("link", node))

    assert tree.decode_quality is expected


def test_given_remark_beside_pdu_when_built_then_remark_is_shown() -> None:
    remark = replace(build_layer("remark"), quality=NodeQuality.MALFORMED)

    (tree,) = _build(build_layer("link"), remark)

    assert [node.field for node in tree.tree] == ["link", "remark"]
    assert tree.decode_quality is DecodeQuality.PARTIAL
