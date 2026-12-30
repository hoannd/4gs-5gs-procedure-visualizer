"""Find the packets that a trace has at two capture points (table C5-2).

tshark dissects a packet of SCTP or TCP only the first time, so S4 finds the
copies in the bytes of the frames.
"""

from array import array
from bisect import bisect_left
from collections.abc import Sequence
from typing import Final

from psim_adapters.wireshark.frame_transports import (
    SCTP,
    TCP,
    FrameTransport,
    list_data_chunks,
)
from psim_core.decoding.repeated_messages import FrameCopy
from psim_core.model.identifiers import CapturedFrame

# The search for the original goes back at least so many packets.
_KNOWN_PACKETS: Final = 200_000
# Ports, sequence number, acknowledgement number, header length and flags.
_TCP_KEY: Final = 14
_TCP_LENGTH_PLACE: Final = 12


class FrameCopies:
    """The copies of the packets with data, by the frame of the original."""

    def __init__(self) -> None:
        """Start without any frame."""
        # The original frame and the points that have the packet.
        self._known: dict[bytes, tuple[int, ...]] = {}
        self._older: dict[bytes, tuple[int, ...]] = {}
        # One entry for each copy, which `find` needs in the order of the
        # originals.
        self._originals = array("I")
        self._copies = array("I")
        self._times = array("q")
        self._points = array("I")
        self._order: array[int] | None = None

    def add(
        self, number: int, transport: FrameTransport, frame: CapturedFrame
    ) -> None:
        """Add the next frame of SCTP or TCP."""
        key = _build_key(transport, frame)
        if key is None:
            return
        point = frame.interface_id
        found = self._known.get(key) or self._older.get(key)
        if found is None:
            self._known[key] = (number, point)
        elif point not in found[1:]:
            self._known[key] = (*found, point)
            self._originals.append(found[0])
            self._copies.append(number)
            self._times.append(frame.ts_ns)
            self._points.append(point)
        # At a point that has the packet already, the sender sent it again.
        if len(self._known) >= _KNOWN_PACKETS:
            self._older, self._known = self._known, {}

    def find(self, frame: int) -> Sequence[FrameCopy]:
        """Return the copies of a frame, one for each other capture point."""
        if self._order is None:
            self._order = array(
                "I",
                sorted(
                    range(len(self._originals)),
                    key=self._originals.__getitem__,
                ),
            )
        start = bisect_left(self._order, frame, key=self._originals.__getitem__)
        found = []
        for index in range(start, len(self._order)):
            place = self._order[index]
            if self._originals[place] != frame:
                break
            found.append(
                FrameCopy(
                    self._copies[place],
                    self._times[place],
                    self._points[place],
                )
            )
        return found


def _build_key(transport: FrameTransport, frame: CapturedFrame) -> bytes | None:
    """Return what is equal in all copies of a packet with data."""
    if transport.ports is None:
        return None
    if transport.protocol == SCTP:
        chunks = b"".join(list_data_chunks(frame.data, transport))
        return transport.hosts + chunks if chunks else None
    if transport.protocol != TCP:
        return None
    start = transport.offset
    head = frame.data[start : start + _TCP_KEY]
    if len(head) < _TCP_KEY:
        return None
    length = frame.original_length - start - (head[_TCP_LENGTH_PLACE] >> 4) * 4
    if length <= 0:
        return None
    return transport.hosts + head + length.to_bytes(4)
