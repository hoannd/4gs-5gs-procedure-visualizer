"""Read the trees of some frames with `tshark -T pdml` (SAD C.4.5)."""

import re
from collections.abc import (
    Collection,
    Container,
    Iterable,
    Iterator,
    Mapping,
    Sequence,
)
from pathlib import Path
from typing import Final
from xml.etree import ElementTree

from psim_adapters.wireshark.programs import PROFILE_NAME, open_program
from psim_adapters.wireshark.simple_frames import (
    ERROR_SEVERITY,
    EXPERT_FIELD,
    GROUP_FIELD,
    MALFORMED_FIELD,
    SEVERITY_FIELD,
    UNDECODED_GROUP,
)
from psim_adapters.wireshark.tshark_fields import build_reading_command
from psim_core.decoding.dissection_tree import DissectionNode
from psim_core.model.errors import ToolError
from psim_core.model.message_detail import NodeKind, NodeQuality

# Above this number, the filter gets near the limit of Linux for one argument
# (128 KiB). Then tshark writes all trees, and the unwanted ones are skipped
# here.
_FILTER_RANGES_MAX: Final = 5_000
# tshark compares a frame with each range in a group, but only when the frame
# is not after the group.
_FILTER_GROUP_SIZE: Final = 50
_PACKET_START: Final = "<packet>\n"
_PACKET_END: Final = "</packet>\n"
_NUMBER_LINE: Final = re.compile(
    r'\s*<field name="num" [^>]*?\bshow="(?P<number>[0-9]+)"'
)
_PROTOCOL_TAG: Final = "proto"
# tshark adds this layer. It is not in the frame.
_SUMMARY_LAYER: Final = "geninfo"


def read_trees(
    trace: Path,
    frames: Collection[int],
    profile: Mapping[str, bytes] | None = None,
    options: Sequence[str] = ("-C", PROFILE_NAME),
) -> Iterator[tuple[int, tuple[DissectionNode, ...]]]:
    """Return the number and the layers of each wanted frame, in order.

    tshark still reads the whole trace, because a message can start in an
    earlier frame.

    Args:
        trace: The file to read.
        frames: Numbers of the wanted frames.
        profile: Files of the profile `psim`, for the option `-C psim`.
        options: More options of tshark.

    Raises:
        ToolError: tshark failed, or its answer is not complete.
    """
    options = [*options, "-T", "pdml"]
    ranges = list_frame_ranges(frames)
    if len(ranges) <= _FILTER_RANGES_MAX:
        options += ["-Y", build_frame_filter(ranges)]
    command = build_reading_command(trace, options)
    count = 0
    with open_program(command, profile=profile) as lines:
        for number, text in select_packets(lines, frames):
            count += 1
            yield number, _build_layers(_parse_packet(text))
    if count != len(frames):
        raise ToolError("tshark did not give the tree of each frame")


def select_packets(
    lines: Iterable[str], frames: Container[int]
) -> Iterator[tuple[int, str]]:
    """Return the number and the XML text of each wanted frame.

    Most frames can be unwanted, and an XML parser is slow. So this function
    finds the frames by the lines that tshark writes around them: a value in
    the tree cannot look like such a line, because tshark escapes `<`.

    Raises:
        ToolError: A frame has no number.
    """
    rows = iter(lines)
    for line in rows:
        if line != _PACKET_START:
            continue
        # The number is in the first layer, before all layers of the frame.
        head = [line]
        number = None
        for row in rows:
            head.append(row)
            if match := _NUMBER_LINE.match(row):
                number = int(match["number"])
                break
            if row == _PACKET_END:
                break
        if number is None:
            raise ToolError("a frame of tshark has no number")
        # An unwanted frame needs no more work: the outer loop skips its
        # lines until the next frame starts.
        if number in frames:
            head += _read_to_end(rows)
            yield number, "".join(head)


def _read_to_end(rows: Iterator[str]) -> Iterator[str]:
    for row in rows:
        yield row
        if row == _PACKET_END:
            return


def list_frame_ranges(frames: Collection[int]) -> list[tuple[int, int]]:
    """Join the numbers that follow each other, as (first, last)."""
    ranges: list[tuple[int, int]] = []
    for number in sorted(frames):
        if ranges and number == ranges[-1][1] + 1:
            ranges[-1] = (ranges[-1][0], number)
        else:
            ranges.append((number, number))
    return ranges


def build_frame_filter(ranges: Sequence[tuple[int, int]]) -> str:
    """Return a display filter for the frames in the ranges.

    A flat list would cost each frame one comparison for each range.
    """
    groups = [
        ranges[start : start + _FILTER_GROUP_SIZE]
        for start in range(0, len(ranges), _FILTER_GROUP_SIZE)
    ]
    return " or ".join(_build_group_filter(group) for group in groups)


def _build_group_filter(ranges: Sequence[tuple[int, int]]) -> str:
    items = (
        str(first) if first == last else f"{first}..{last}"
        for first, last in ranges
    )
    return (
        f"(frame.number >= {ranges[0][0]} and "
        f"frame.number <= {ranges[-1][1]} and "
        f"frame.number in {{{', '.join(items)}}})"
    )


def _parse_packet(text: str) -> ElementTree.Element:
    # The parser reads what the pinned tshark writes, not a file from outside.
    try:
        return ElementTree.fromstring(text)  # noqa: S314
    except ElementTree.ParseError as err:
        raise ToolError("the answer of tshark is not clear") from err


def _build_layers(packet: ElementTree.Element) -> tuple[DissectionNode, ...]:
    return tuple(
        _build_node(layer)
        for layer in packet
        if layer.get("name") != _SUMMARY_LAYER
    )


def _build_node(element: ElementTree.Element) -> DissectionNode:
    size = int(element.get("size", "0"))
    name = element.get("name", "")
    return DissectionNode(
        field=name,
        label=element.get("showname") or element.get("show", ""),
        children=tuple(_build_node(child) for child in element),
        value=element.get("show"),
        kind=(
            NodeKind.PROTO if element.tag == _PROTOCOL_TAG else NodeKind.FIELD
        ),
        quality=_find_quality(element, name),
        offset=int(element.get("pos", "0")) if size else None,
        length=size or None,
    )


def _find_quality(element: ElementTree.Element, name: str) -> NodeQuality:
    """Read the remarks on a node, as `sharkd_frame_reader` does."""
    if name == MALFORMED_FIELD:
        return NodeQuality.MALFORMED
    remarks = {
        (detail.get("name"), detail.get("show"))
        for remark in element.iterfind(f"field[@name='{EXPERT_FIELD}']")
        for detail in remark
    }
    if (SEVERITY_FIELD, ERROR_SEVERITY) in remarks:
        return NodeQuality.MALFORMED
    if (GROUP_FIELD, UNDECODED_GROUP) in remarks:
        return NodeQuality.UNKNOWN
    return NodeQuality.OK
