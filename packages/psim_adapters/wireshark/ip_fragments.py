"""Find the IP fragments that no longer have the start of their packet.

Only the first fragment of a user packet shows that it is one. S1 drops it
with the display filter, and the other fragments stay behind with the data of
the user. A fragment without its start is of no use to a dissector either.
"""

from collections import defaultdict
from collections.abc import Iterable, Iterator
from typing import Final, NamedTuple

from psim_adapters.wireshark.tshark_fields import FieldRow

# One value for each IPv4 header of the frame.
_IPV4_FIELDS: Final = (
    "ip.src",
    "ip.dst",
    "ip.proto",
    "ip.id",
    "ip.frag_offset",
    "ip.flags.mf",
    "ip.len",
    "ip.hdr_len",
)
_IPV6_FIELDS: Final = (
    "ipv6.src",
    "ipv6.dst",
    "ipv6.fraghdr.ident",
    "ipv6.fraghdr.offset",
    "ipv6.fraghdr.more",
    "ipv6.plen",
)
FRAGMENT_FIELDS: Final = (*_IPV4_FIELDS, *_IPV6_FIELDS)
_TRUE: Final = "True"
# Offsets count in units of 8 bytes.
_UNIT: Final = 8
_FRAGMENT_HEADER_LENGTH: Final = 8
# Fragments of one packet are close together. A sender uses the same number
# again soon, because it has 16 bits only.
_DISTANCE_MAX: Final = 10_000


class _Fragment(NamedTuple):
    frame: int
    key: tuple[str, ...]
    offset: int
    # Where the next fragment starts, or None after the last one.
    end: int | None


def find_orphans(rows: Iterable[FieldRow]) -> frozenset[int]:
    """Return the numbers of the frames to drop.

    Args:
        rows: The `FRAGMENT_FIELDS` of all frames, from the frame 1 on.
    """
    starts: list[_Fragment] = []
    waiting: dict[tuple[tuple[str, ...], int], list[_Fragment]]
    waiting = defaultdict(list)
    for frame, row in enumerate(rows, start=1):
        for fragment in _list_fragments(frame, row):
            if fragment.offset == 0:
                starts.append(fragment)
            else:
                waiting[fragment.key, fragment.offset].append(fragment)
    for start in starts:
        end = start.end
        while end is not None:
            candidates = waiting[start.key, end]
            nearest = min(
                candidates,
                key=lambda item: abs(item.frame - start.frame),
                default=None,
            )
            if (
                nearest is None
                or abs(nearest.frame - start.frame) > _DISTANCE_MAX
            ):
                break
            candidates.remove(nearest)
            end = nearest.end
    return frozenset(item.frame for items in waiting.values() for item in items)


def _list_fragments(frame: int, row: FieldRow) -> Iterator[_Fragment]:
    for header in zip(
        *(row.get(name, ()) for name in _IPV4_FIELDS), strict=False
    ):
        *key, offset, more, length, header_length = header
        if offset != "0" or more == _TRUE:
            size = int(length) - int(header_length)
            yield _build_fragment(frame, tuple(key), int(offset), more, size)
    if "ipv6.fraghdr.ident" in row:
        # In a tunnel, the outer addresses are the same for all fragments.
        source, destination, ident, offset, more, length = (
            row[name][0] for name in _IPV6_FIELDS
        )
        yield _build_fragment(
            frame,
            (source, destination, ident),
            int(offset),
            more,
            int(length) - _FRAGMENT_HEADER_LENGTH,
        )


def _build_fragment(
    frame: int, key: tuple[str, ...], offset: int, more: str, size: int
) -> _Fragment:
    end = offset + size // _UNIT if more == _TRUE else None
    return _Fragment(frame, key, offset, end)
