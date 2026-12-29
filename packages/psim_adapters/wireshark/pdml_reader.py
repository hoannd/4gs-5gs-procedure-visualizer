"""Read the trees of some frames with `tshark -T pdml` (SAD C.4.5)."""

from collections.abc import Collection, Iterator, Mapping, Sequence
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

# One argument of a program has at most 128 KiB on Linux.
_FILTER_LENGTH_MAX: Final = 100_000
_PROTOCOL_TAG: Final = "proto"
# tshark adds this layer. It is not in the frame.
_SUMMARY_LAYER: Final = "geninfo"
_NUMBER_FIELD: Final = "num"


def read_trees(
    trace: Path,
    frames: Collection[int],
    options: Sequence[str] = ("-C", PROFILE_NAME),
    profile: Mapping[str, bytes] | None = None,
) -> Iterator[tuple[int, tuple[DissectionNode, ...]]]:
    """Return the number and the layers of each wanted frame, in order.

    tshark still reads the whole trace, because a message can start in an
    earlier frame.

    Args:
        trace: The file to read.
        frames: Numbers of the wanted frames.
        options: More options of tshark.
        profile: Files of the profile `psim`, for the option `-C psim`.

    Raises:
        ToolError: tshark failed, or its answer is not complete.
    """
    options = [*options, "-T", "pdml"]
    frame_filter = build_frame_filter(frames)
    if len(frame_filter) <= _FILTER_LENGTH_MAX:
        options += ["-Y", frame_filter]
    command = build_reading_command(trace, options)
    count = 0
    with open_program(command, profile=profile) as lines:
        for packet in _iterate_packets(lines):
            number = _read_number(packet)
            if number in frames:
                count += 1
                yield number, _build_layers(packet)
    if count != len(frames):
        raise ToolError("tshark did not give the tree of each frame")


def _iterate_packets(lines: Iterator[str]) -> Iterator[ElementTree.Element]:
    # The parser reads what the pinned tshark writes, not a file from outside.
    parser: ElementTree.XMLPullParser[ElementTree.Element]
    parser = ElementTree.XMLPullParser(["start", "end"])
    root: ElementTree.Element | None = None
    for line in lines:
        try:
            parser.feed(line)
            events = list(parser.read_events())
        except ElementTree.ParseError as err:
            raise ToolError("the answer of tshark is not clear") from err
        for event in events:
            # The last item is the element, and the first one its state.
            element = event[-1]
            if not isinstance(element, ElementTree.Element):
                continue
            if root is None:
                root = element
            if event[0] == "end" and element.tag == "packet":
                yield element
                # Without this, all frames would stay in the memory.
                root.clear()


def build_frame_filter(frames: Collection[int]) -> str:
    """Return a display filter for the frames, with ranges to keep it short."""
    ranges: list[list[int]] = []
    for number in sorted(frames):
        if ranges and number == ranges[-1][1] + 1:
            ranges[-1][1] = number
        else:
            ranges.append([number, number])
    items = (
        str(first) if first == last else f"{first}..{last}"
        for first, last in ranges
    )
    return f"frame.number in {{{', '.join(items)}}}"


def _read_number(packet: ElementTree.Element) -> int:
    for item in packet.iterfind(f"{_PROTOCOL_TAG}[@name='geninfo']/field"):
        if item.get("name") == _NUMBER_FIELD:
            return int(item.get("show", ""))
    raise ToolError("a frame of tshark has no number")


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
