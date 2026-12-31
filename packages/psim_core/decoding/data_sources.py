"""What the popup must know about the blocks of bytes of a frame (E.4.4).

The dissector gives the blocks and their names. This module adds where the
parts of a joined block came from, the bytes before S3 changed the frame, and
the place of each body that people read as text (ADR-PSIM-083).
"""

from collections.abc import Collection, Iterable, Iterator, Sequence
from dataclasses import replace
from typing import Final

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
)

# S3 starts each comment that it writes in a frame with this text.
COMMENT_PREFIX: Final = "PSIM: "

ORIGINAL_NAME: Final = "Original"


def add_fragments(
    frame: DissectedFrame, fields: Collection[str]
) -> DissectedFrame:
    """Say which frames carried the parts of each joined block.

    Args:
        frame: The answer of the dissector.
        fields: The fields that have the number of such a frame.
    """
    found: dict[int, list[SourceFragment]] = {}
    for node in _iterate_nodes(frame.layers):
        if (
            node.field in fields
            and node.value is not None
            and node.offset is not None
            and node.length
        ):
            fragment = _build_fragment(frame, node, int(node.value))
            found.setdefault(node.source, []).append(fragment)
    return replace(
        frame,
        sources=tuple(
            source.model_copy(update={"fragments": tuple(found[source.id])})
            if source.id in found
            else source
            for source in frame.sources
        ),
    )


def add_original(
    frame: DissectedFrame, data: bytes, comments: Iterable[str]
) -> DissectedFrame:
    """Add the bytes that the frame had before S3 changed it.

    Args:
        frame: The answer of the dissector for the changed frame.
        data: The same frame in the trace that S3 read.
        comments: The comments of the frame. Those of S3 become the note.

    Raises:
        ToolError: The two frames do not have the same length.
    """
    first, *others = frame.sources
    if len(data) != first.length:
        raise ToolError(
            f"frame {frame.number} has another length in the original trace"
        )
    if data == first.data:
        return frame
    changed = first.model_copy(
        update={
            "kind": DataSourceKind.DECIPHERED,
            "note": "; ".join(list_own_comments(comments)) or None,
        }
    )
    original = DataSource(
        id=len(frame.sources),
        name=ORIGINAL_NAME,
        kind=DataSourceKind.ORIGINAL,
        length=len(data),
        data=data,
    )
    return replace(frame, sources=(changed, *others, original))


def list_own_comments(comments: Iterable[str]) -> tuple[str, ...]:
    """Return the comments of S3, without the text that they start with."""
    return tuple(
        dict.fromkeys(
            comment.removeprefix(COMMENT_PREFIX)
            for comment in comments
            if comment.startswith(COMMENT_PREFIX)
        )
    )


def list_text_bodies(
    tree: Iterable[DetailNode], rules: Sequence[TextBodyRule]
) -> tuple[TextBody, ...]:
    """Return the place of each body that people read as text."""
    formats = {rule.field: rule.format for rule in rules}
    return tuple(_find_text_bodies(tree, formats))


def move_sources(
    sources: Iterable[DataSource], first: int, frame_name: str
) -> tuple[DataSource, ...]:
    """Put the blocks of a second frame after those of the first one.

    Args:
        sources: The blocks of the second frame.
        first: The number of blocks of the first frame.
        frame_name: The new name of the block with the whole frame.
    """
    return tuple(_move_source(source, first, frame_name) for source in sources)


def _move_source(source: DataSource, first: int, frame_name: str) -> DataSource:
    update: dict[str, object] = {"id": source.id + first}
    if source.id == 0:
        update["name"] = frame_name
    if source.fragments is not None:
        update["fragments"] = tuple(
            fragment
            if fragment.place is None
            else fragment.model_copy(
                update={
                    "place": fragment.place.model_copy(
                        update={"source": fragment.place.source + first}
                    )
                }
            )
            for fragment in source.fragments
        )
    return source.model_copy(update=update)


def _build_fragment(
    frame: DissectedFrame, node: DissectionNode, number: int
) -> SourceFragment:
    offset, length = node.offset or 0, node.length or 0
    fragment = SourceFragment(frame=number, offset=offset, length=length)
    if number != frame.number:
        return fragment
    part = frame.sources[node.source].data[offset : offset + length]
    # The dissector does not say where it took the part from.
    for source in frame.sources[: node.source]:
        start = source.data.find(part)
        if start >= 0 and source.data.find(part, start + 1) < 0:
            place = FragmentPlace(source=source.id, offset=start)
            return fragment.model_copy(update={"place": place})
    return fragment


def _find_text_bodies(
    nodes: Iterable[DetailNode], formats: dict[str, TextFormat]
) -> Iterator[TextBody]:
    for node in nodes:
        found = formats.get(node.field or "")
        if (
            found is None
            or node.source is None
            or node.offset is None
            or not node.length
        ):
            yield from _find_text_bodies(node.children or (), formats)
            continue
        yield TextBody(
            source=node.source,
            offset=node.offset,
            length=node.length,
            format=found,
        )


def _iterate_nodes(
    nodes: Iterable[DissectionNode],
) -> Iterator[DissectionNode]:
    for node in nodes:
        yield node
        yield from _iterate_nodes(node.children)
