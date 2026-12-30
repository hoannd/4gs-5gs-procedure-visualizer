"""Change the real values in the labels of a message detail.

A label shows a value as the dissector writes it. The label of a node around
it can repeat the value, also as a row of hexadecimal digits or of bits.
"""

import re
from collections.abc import Iterable, Mapping
from typing import Final

from psim_core.publication.false_values import REMOVED_TEXT

# The dissector cuts a long label, so its end can be a part of a value.
LABEL_LIMIT: Final = 230
_LEAST_PART: Final = 5
_CLEAR_RUN: Final = 8

_HEX_RUN: Final = re.compile(r"(?<![0-9A-Za-z])[0-9a-f]{4,}")
# `.... 0001 = name`: the bits of the node, with a point for each other bit.
_BIT_TEMPLATE: Final = re.compile(r"^([01. ]{4,}) = ")
_BIT_LENGTH: Final = re.compile(
    r"\[bit length (?P<length>[0-9]+)(?:, [0-9]+ LSB pad bits)?"
    r"(?:, (?P<bits>[01. ]+?)(?: decimal value (?P<number>[0-9]+))?(?=\]|$))?"
)

_NUMBER: Final = re.compile(r"(?<![0-9A-Za-z.])(?:0x[0-9a-f]+|[0-9]+)\b")

type _Edit = tuple[int, int, str]


class LabelRewriter:
    """Replace the texts of one message detail."""

    def __init__(self, pairs: Mapping[str, str]) -> None:
        """Take each clear text of a real value, and its false text."""
        self._pairs = dict(pairs)
        self._pattern = _compile(self._pairs)

    def rewrite(
        self,
        label: str,
        local_pairs: Mapping[str, str],
        old: bytes = b"",
        new: bytes = b"",
    ) -> str:
        """Return the label with the false values.

        Args:
            label: The label of a node.
            local_pairs: Short texts, such as a small number. They say
                nothing clear, so they count only near their own node.
            old: The real bytes of the node.
            new: The bytes that take their place.
        """
        edits: list[_Edit] = []
        for pairs, pattern in (
            (self._pairs, self._pattern),
            (local_pairs, _compile(local_pairs)),
        ):
            if pattern is not None:
                _add(
                    edits,
                    (
                        (*match.span(), pairs[match[0]])
                        for match in pattern.finditer(label)
                    ),
                )
        if old != new:
            _add(edits, _find_bits(label, old, new))
            _add(edits, _find_hex(label, old.hex(), new.hex()))
        if len(label) >= LABEL_LIMIT:
            _add(edits, self._find_cut_value(label))
        for start, end, text in sorted(edits, reverse=True):
            label = label[:start] + text + label[end:]
        return label

    def _find_cut_value(self, label: str) -> Iterable[_Edit]:
        for real in self._pairs:
            for size in range(len(real) - 1, _LEAST_PART - 1, -1):
                if label.endswith(real[:size]):
                    yield len(label) - size, len(label), REMOVED_TEXT
                    return


def read_bit_length(label: str) -> int | None:
    """Return how many bits of the node belong to its value."""
    found = _BIT_LENGTH.search(label)
    if found:
        return int(found["length"])
    template = _BIT_TEMPLATE.match(label)
    if template:
        return sum(char in "01" for char in template[1])
    return None


def read_bit_number(label: str) -> str | None:
    """Return the decimal number that a label gives for its bits."""
    found = _BIT_LENGTH.search(label)
    return found["number"] if found else None


def _compile(pairs: Mapping[str, str]) -> re.Pattern[str] | None:
    if not pairs:
        return None
    # The longest text counts, and a value never starts inside a number.
    return re.compile(
        "|".join(
            f"{r'(?<![0-9A-Za-z.])' if text[0].isalnum() else ''}"
            f"{re.escape(text)}"
            f"{r'(?![0-9A-Za-z]|\.[0-9])' if text[-1].isalnum() else ''}"
            for text in sorted(pairs, key=len, reverse=True)
        )
    )


def _add(edits: list[_Edit], found: Iterable[_Edit]) -> None:
    for start, end, text in found:
        if all(end <= first or last <= start for first, last, _ in edits):
            edits.append((start, end, text))


def _find_hex(label: str, old: str, new: str) -> Iterable[_Edit]:
    for match in _HEX_RUN.finditer(label):
        run = match[0]
        place = old.find(run)
        while place > 0 and place % 2:
            place = old.find(run, place + 1)
        # A short row that is not the start can be there by chance.
        if place > 0 and len(run) < _CLEAR_RUN:
            continue
        if place >= 0 and new[place : place + len(run)] != run:
            yield *match.span(), new[place : place + len(run)]


def _find_bits(label: str, old: bytes, new: bytes) -> Iterable[_Edit]:
    template = _BIT_TEMPLATE.match(label)
    if template:
        yield *template.span(1), _change_bits(template[1], old, new)
        yield from _find_template_number(label, template, old, new)
    found = _BIT_LENGTH.search(label)
    if not found or found["bits"] is None:
        return
    yield *found.span("bits"), _change_bits(found["bits"], old, new)
    if found["number"]:
        length = int(found["length"])
        real, false = (_cut_number(data, length) for data in (old, new))
        if real.startswith(found["number"]):
            yield *found.span("number"), false


def _find_template_number(
    label: str, template: re.Match[str], old: bytes, new: bytes
) -> Iterable[_Edit]:
    """Change the number after a template, such as one digit of an IMEI."""
    drawing = template[1].replace(" ", "")
    real, false = (
        "".join(
            bit
            for char, bit in zip(drawing, _list_bits(data), strict=False)
            if char in "01"
        )
        for data in (old, new)
    )
    if not real or real == false:
        return
    for match in _NUMBER.finditer(label, template.end()):
        text = match[0]
        if int(text, 0 if text.startswith("0x") else 10) == int(real, 2):
            number = int(false, 2)
            width = len(text) - 2
            yield (
                *match.span(),
                f"0x{number:0{width}x}"
                if text.startswith("0x")
                else str(number),
            )


def _list_bits(data: bytes) -> str:
    return f"{int.from_bytes(data):0{8 * len(data)}b}"


def _cut_number(data: bytes, length: int) -> str:
    return str(int.from_bytes(data) >> max(8 * len(data) - length, 0))


def _change_bits(text: str, old: bytes, new: bytes) -> str:
    """Return the same drawing with the new bits. The spaces stay."""
    bits = [_list_bits(data) for data in (old, new)]
    index = 0
    changed = []
    for char in text:
        shown = char
        if char != " ":
            if char in "01" and index < len(bits[0]):
                # A bit that is not one of the node has an unknown origin.
                shown = bits[1][index] if bits[0][index] == char else "."
            index += 1
        changed.append(shown)
    return "".join(changed)
