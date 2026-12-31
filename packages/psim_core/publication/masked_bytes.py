"""The bytes of a message detail while the privacy filter changes them.

One value can be in several blocks: in the frame, in the joined body of a
message, and in the few bits that the dissector took out of the frame. The
nodes of the tree point to one of them, so this module finds the others.
"""

from collections.abc import Iterable, Iterator, Mapping, Sequence
from typing import Final

from psim_core.model.message_detail import (
    DataSource,
    MaskedRange,
    pair_originals,
)

# A person sees a row of `*` in the column with the characters.
PATTERN: Final = b"*"

# The shortest row of bytes that shows that two places are copies.
_COPY_LENGTH: Final = 8


class MaskedBytes:
    """One block: the real bytes, the new ones, and the changed places."""

    def __init__(self, data: bytes) -> None:
        """Start with a block that has no change."""
        self.old = data
        self.new = bytearray(data)
        self._marks = bytearray(len(data))

    def write(self, start: int, data: bytes) -> None:
        """Put false bytes in the place of the real ones.

        The mark goes from the first changed byte to the last one, so a false
        value that keeps a digit in the middle is still one range.
        """
        old = self.old[start : start + len(data)]
        self.new[start : start + len(old)] = data[: len(old)]
        changed = [i for i, byte in enumerate(old) if byte != data[i]]
        if changed:
            first, last = changed[0], changed[-1] + 1
            self._marks[start + first : start + last] = b"\1" * (last - first)

    def hide(self, start: int, end: int) -> None:
        """Put the fixed pattern on a range."""
        end = min(end, len(self.old))
        size = max(end - start, 0)
        self.new[start:end] = PATTERN * size
        self._marks[start:end] = b"\1" * size

    def copy(self, index: int, other: MaskedBytes, place: int) -> None:
        """Take the new byte, and its mark, from the same byte elsewhere."""
        self.new[index] = other.new[place]
        self._marks[index] = other._marks[place]

    def is_changed(self, start: int, end: int) -> bool:
        """Tell whether a range has a mark."""
        return any(self._marks[start:end])

    def list_ranges(self) -> Iterator[tuple[int, int]]:
        """Return the start and the end of each changed range."""
        start = None
        for index, mark in enumerate([*self._marks, 0]):
            if mark and start is None:
                start = index
            elif not mark and start is not None:
                yield start, index
                start = None


class MaskedSources:
    """All blocks of one message detail."""

    def __init__(self, sources: Sequence[DataSource]) -> None:
        """Read the blocks. No byte has a node yet."""
        self._sources = sources
        self.blocks = {item.id: MaskedBytes(item.data) for item in sources}
        self._covered = {item.id: bytearray(len(item.data)) for item in sources}
        self._originals = pair_originals(sources)
        self._places: Mapping[bytes, tuple[int, int]] | None = None

    def cover(self, source: int, start: int, end: int) -> None:
        """Say that a node describes these bytes."""
        block = self._covered[source]
        end = min(end, len(block))
        block[start:end] = b"\1" * max(end - start, 0)

    def carry(
        self,
        inner: tuple[int, int, int],
        outer: tuple[int, int, int],
        length: int | None,
    ) -> None:
        """Repeat the changes of a part in the block that it came from.

        Args:
            inner: The block, the start and the end of the changed part.
            outer: The range around it in the other block.
            length: The number of bits of the part that have a meaning.
        """
        source, start, end = inner
        block = self.blocks[source]
        old = _to_bits(block.old[start:end])[:length]
        new = _to_bits(bytes(block.new[start:end]))[:length]
        target, first, last = outer
        around = self.blocks[target]
        if length is not None:
            # The dissector counts only whole bytes, so the last bits of an
            # ID can be in the byte after the range.
            last += 1
        bits = _to_bits(around.old[first:last])
        place = bits.find(old)
        if old and place >= 0 and bits.find(old, place + 1) < 0:
            # Another part can already have a change in this range.
            now = _to_bits(bytes(around.new[first:last]))
            now = now[:place] + new + now[place + len(new) :]
            byte = place // 8
            stop = (place + len(new) + 7) // 8
            around.write(first + byte, _to_bytes(now)[byte:stop])
            return
        # The part has another form there, such as a compressed header.
        self._repeat_copies(target, range(first, min(last, len(around.old))))

    def hide_unknown(self) -> None:
        """Change each byte that no node describes.

        It is a header below the message, another message of the frame, or a
        copy of a part of this message. Only the copy can stay readable.
        """
        for source, covered in self._covered.items():
            if source in self._originals:
                continue
            self._repeat_copies(
                source, [i for i, mark in enumerate(covered) if not mark]
            )

    def follow_changed(self) -> None:
        """Hide in the original bytes what is hidden in the changed ones.

        No node points to the original bytes. A byte that S3 kept gets the
        same new form. A byte that S3 changed stays when the message shows
        the new byte, and gets the pattern when the message hides it.
        """
        for source, target in self._originals.items():
            original, changed = self.blocks[source], self.blocks[target]
            for index, byte in enumerate(original.old):
                if byte == changed.old[index]:
                    original.copy(index, changed, index)
                elif changed.is_changed(index, index + 1):
                    original.hide(index, index + 1)

    def list_sources(self) -> tuple[DataSource, ...]:
        """Return the blocks with the new bytes."""
        return tuple(
            item.model_copy(update={"data": bytes(self.blocks[item.id].new)})
            for item in self._sources
        )

    def list_ranges(self) -> tuple[MaskedRange, ...]:
        """Return the changed ranges of all blocks."""
        return tuple(
            MaskedRange(source=source, offset=start, length=end - start)
            for source, block in self.blocks.items()
            for start, end in block.list_ranges()
        )

    def _repeat_copies(self, source: int, indexes: Iterable[int]) -> None:
        """Copy the changed form of known bytes, and hide all other bytes."""
        block = self.blocks[source]
        wanted = set(indexes)
        for index in sorted(wanted):
            if index not in wanted:
                continue
            found = self._find_copy(source, index, wanted)
            if not found:
                block.hide(index, index + 1)
                continue
            other, place, size = found
            for step in range(size):
                block.copy(index + step, self.blocks[other], place + step)
                wanted.discard(index + step)

    def _find_copy(
        self, source: int, index: int, wanted: set[int]
    ) -> tuple[int, int, int] | None:
        """Return the block, the place and the length of the same bytes."""
        old = self.blocks[source].old
        found = self._index_places().get(old[index : index + _COPY_LENGTH])
        if found is None:
            return None
        other, place = found
        # The bytes of the range itself are no source for the range.
        if other == source and place in wanted:
            return None
        data, covered = self.blocks[other].old, self._covered[other]
        size = 0
        while (
            index + size in wanted
            and place + size < len(data)
            and covered[place + size]
            and data[place + size] == old[index + size]
            and not (other == source and place + size in wanted)
        ):
            size += 1
        return (other, place, size) if size >= _COPY_LENGTH else None

    def _index_places(self) -> Mapping[bytes, tuple[int, int]]:
        if self._places is None:
            self._places = {
                block.old[start : start + _COPY_LENGTH]: (source, start)
                for source, block in self.blocks.items()
                for start in range(len(block.old) - _COPY_LENGTH + 1)
                if all(self._covered[source][start : start + _COPY_LENGTH])
            }
        return self._places


def _to_bits(data: bytes) -> str:
    return f"{int.from_bytes(data):0{8 * len(data)}b}" if data else ""


def _to_bytes(bits: str) -> bytes:
    return int(bits, 2).to_bytes(len(bits) // 8)
