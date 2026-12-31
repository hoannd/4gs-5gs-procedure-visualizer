"""The Detail pass: read the tree and the bytes of frames with sharkd.

SAD-PSIM-001, C.4.4. The names of the keys are in table C4-3.
"""

import base64
from collections.abc import Iterable, Iterator, Mapping, Sequence
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Any, Final

from psim_adapters.wireshark.frame_links import restore_numbers
from psim_adapters.wireshark.sharkd_session import (
    REQUEST_SECONDS,
    SharkdSession,
)
from psim_adapters.wireshark.simple_frames import (
    EXPERT_FIELD,
    GROUP_FIELD,
    MALFORMED_FIELD,
    SEVERITY_FIELD,
)
from psim_core.decoding.dissection_tree import DissectionNode
from psim_core.decoding.message_tree import DissectedFrame
from psim_core.model.errors import ToolError
from psim_core.model.message_detail import (
    DataSource,
    DataSourceKind,
    NodeKind,
    NodeQuality,
)

_ATTEMPTS: Final = 2
_TEXT_FIELD: Final = "text"
_ERROR: Final = "Error"
_UNDECODED: Final = "Undecoded"
# The first word of the name that a dissector gives to a block of bytes.
_SOURCE_KINDS: Final = {
    "Reassembled": DataSourceKind.REASSEMBLED,
    "Decrypted": DataSourceKind.DECRYPTED,
}


class SharkdFrameReader:
    """Read some frames of a derived trace in one session."""

    def __init__(
        self,
        profile: Mapping[str, bytes],
        *,
        request_seconds: float = REQUEST_SECONDS,
        command: tuple[str, ...] = ("sharkd",),
    ) -> None:
        """Take the files of the profile for one manifest."""
        self._profile = profile
        self._request_seconds = request_seconds
        self._command = command

    def read(
        self,
        trace: Path,
        frames: Iterable[int],
        numbers: Sequence[int] | None = None,
    ) -> Iterator[DissectedFrame]:
        """Return each frame once, in the order of the trace.

        After a failure, a new session tries the frame again. A second
        failure gives a frame with an error, and the next frame follows.

        Args:
            trace: The file to load.
            frames: Numbers of frames in the derived trace.
            numbers: When the file has only some frames, the number of each
                in the derived trace.

        Raises:
            ToolError: sharkd is not installed or cannot read the trace.
        """
        waiting = sorted(set(frames), reverse=True)
        failures = 0
        while waiting:
            with self._open(trace) as session:
                while waiting:
                    number = waiting[-1]
                    try:
                        frame = self._read_frame(session, number, numbers)
                    except ToolError as err:
                        failures += 1
                        if failures < _ATTEMPTS:
                            break
                        frame = DissectedFrame(number, (), (), str(err))
                    waiting.pop()
                    yield frame
                    is_lost = failures > 0 and frame.error is not None
                    failures = 0
                    if is_lost:
                        break

    def _open(self, trace: Path) -> AbstractContextManager[SharkdSession]:
        return SharkdSession.open(trace, self._profile, self._command)

    def _read_frame(
        self,
        session: SharkdSession,
        number: int,
        numbers: Sequence[int] | None,
    ) -> DissectedFrame:
        position = number if numbers is None else numbers.index(number) + 1
        answer = session.request(
            "frame",
            self._request_seconds,
            frame=position,
            proto=True,
            bytes=True,
        )
        try:
            if numbers is not None:
                restore_numbers(answer["tree"], numbers)
            return DissectedFrame(
                number,
                tuple(_build_node(item) for item in answer["tree"]),
                tuple(_build_sources(answer)),
            )
        except (IndexError, KeyError, TypeError, ValueError) as err:
            raise ToolError("the answer of sharkd is not clear") from err


def _build_sources(answer: dict[str, Any]) -> Iterator[DataSource]:
    blocks = [
        {"name": "Frame", "bytes": answer["bytes"]},
        *answer.get("ds", ()),
    ]
    for number, block in enumerate(blocks):
        name = block["name"]
        data = base64.b64decode(block["bytes"], validate=True)
        kind = (
            DataSourceKind.FRAME
            if number == 0
            else _SOURCE_KINDS.get(name.partition(" ")[0])
        )
        # A field of the contract without a value must stay out.
        optional: dict[str, Any] = {} if kind is None else {"kind": kind}
        yield DataSource(
            id=number,
            name=name,
            length=len(data),
            data=data,
            **optional,
        )


def _build_node(item: dict[str, Any]) -> DissectionNode:
    name = item["fn"]
    children = tuple(_build_node(child) for child in item.get("n", ()))
    offset, length = item.get("h", (None, None))
    return DissectionNode(
        # sharkd gives this name to a line that belongs to no field.
        field="" if name == _TEXT_FIELD else name,
        label=item["l"],
        children=children,
        value=_read_value(name, item.get("f", "")),
        kind=_find_kind(item),
        quality=_find_quality(name, children),
        source=item.get("ds", 0),
        offset=offset,
        length=length,
    )


def _read_value(name: str, display_filter: str) -> str | None:
    """Take the value from a filter such as `udp.port == 53`."""
    head = f"{name} == "
    if not display_filter.startswith(head):
        return None
    return display_filter.removeprefix(head).strip('"')


def _find_kind(item: dict[str, Any]) -> NodeKind:
    # sharkd marks a remark as a protocol too, so look at the name first.
    if item["fn"].startswith(EXPERT_FIELD):
        return NodeKind.EXPERT
    if item.get("t") == NodeKind.PROTO:
        return NodeKind.PROTO
    return NodeKind.GENERATED if item.get("g") else NodeKind.FIELD


def _find_quality(
    name: str, children: tuple[DissectionNode, ...]
) -> NodeQuality:
    if name == MALFORMED_FIELD:
        return NodeQuality.MALFORMED
    remarks = {
        (detail.field, detail.value)
        for child in children
        if child.field == EXPERT_FIELD
        for detail in child.children
    }
    if (SEVERITY_FIELD, _ERROR) in remarks:
        return NodeQuality.MALFORMED
    if (GROUP_FIELD, _UNDECODED) in remarks:
        return NodeQuality.UNKNOWN
    return NodeQuality.OK
