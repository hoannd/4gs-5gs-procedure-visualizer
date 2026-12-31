from collections.abc import Sequence

import pytest

from psim_core.decoding.data_sources import (
    add_fragments,
    add_original,
    list_text_bodies,
    move_sources,
)
from psim_core.decoding.dissection_tree import DissectionNode
from psim_core.decoding.message_tree import DissectedFrame
from psim_core.model.dissection_rules import TextBodyRule
from psim_core.model.errors import ToolError
from psim_core.model.message_detail import (
    DataSource,
    DataSourceKind,
    DetailNode,
    FragmentPlace,
    SourceFragment,
    TextBody,
    TextFormat,
    pair_originals,
)

HEAD = b"head"
TAIL = b"tail"
RULES = [TextBodyRule(field="text", format=TextFormat.JSON)]


def _build_frame(
    *blocks: bytes, layers: Sequence[DissectionNode] = ()
) -> DissectedFrame:
    return DissectedFrame(
        7,
        tuple(layers),
        tuple(
            DataSource(id=index, name=f"b{index}", length=len(data), data=data)
            for index, data in enumerate(blocks)
        ),
    )


def _build_part(number: int, offset: int) -> DissectionNode:
    return DissectionNode(
        "part", "", value=str(number), source=1, offset=offset, length=4
    )


def _build_joined(*blocks: bytes) -> DissectedFrame:
    parts = (_build_part(5, 0), _build_part(7, 4))
    layer = DissectionNode("parts", "", parts, source=1, offset=0, length=8)
    return add_fragments(_build_frame(*blocks, layers=[layer]), {"part"})


def test_given_joined_block_when_described_then_frames_of_its_parts() -> None:
    frame = _build_joined(b"xx" + TAIL, HEAD + TAIL)

    assert frame.sources[0].fragments is None
    assert frame.sources[1].fragments == (
        SourceFragment(frame=5, offset=0, length=4),
        SourceFragment(
            frame=7,
            offset=4,
            length=4,
            place=FragmentPlace(source=0, offset=2),
        ),
    )


def test_given_part_at_two_places_when_described_then_no_place() -> None:
    frame = _build_joined(TAIL + TAIL, HEAD + TAIL)

    fragments = frame.sources[1].fragments or ()
    assert [fragment.place for fragment in fragments] == [None, None]


def test_given_changed_frame_when_original_added_then_both_blocks() -> None:
    comments = ["PSIM: nas-1, open", "of a person", "PSIM: nas-1, open"]

    frame = add_original(_build_frame(b"abc", b"x"), b"aXc", comments)

    changed, joined, original = frame.sources
    assert (changed.kind, changed.data) == (DataSourceKind.DECIPHERED, b"abc")
    assert changed.note == "nas-1, open"
    assert joined.kind is None
    assert (original.id, original.kind) == (2, DataSourceKind.ORIGINAL)
    assert original.data == b"aXc"
    assert pair_originals(frame.sources) == {2: 0}


def test_given_equal_bytes_when_original_added_then_no_new_block() -> None:
    frame = _build_frame(b"abc")

    assert add_original(frame, b"abc", ["PSIM: x"]) is frame


def test_given_other_length_when_original_added_then_refused() -> None:
    with pytest.raises(ToolError, match="frame 7 has another length"):
        add_original(_build_frame(b"abc"), b"ab", ["PSIM: x"])


def test_given_second_frame_when_moved_then_its_places_follow() -> None:
    frame = _build_joined(TAIL, HEAD + TAIL)

    first, joined = move_sources(frame.sources, 3, "Frame 7")

    assert (first.id, first.name) == (3, "Frame 7")
    assert (joined.id, joined.name) == (4, "b1")
    places = [fragment.place for fragment in joined.fragments or ()]
    assert places == [None, FragmentPlace(source=3, offset=0)]


def test_given_text_in_tree_when_listed_then_its_place_once() -> None:
    inner = DetailNode(label="in", field="text", source=2, offset=4, length=1)
    text = DetailNode(
        label="t",
        field="text",
        source=2,
        offset=3,
        length=9,
        children=(inner,),
    )
    empty = DetailNode(label="e", field="text")
    tree = [DetailNode(label="m", field="m", children=(empty, text))]

    assert list_text_bodies(tree, RULES) == (
        TextBody(source=2, offset=3, length=9, format=TextFormat.JSON),
    )
    assert list_text_bodies(tree, []) == ()
