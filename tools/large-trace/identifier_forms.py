"""Find an identifier in the bytes of a frame, and put another in its place.

A trace has one identifier in several forms: as text, as text that HPACK
compressed, or as digits in half bytes. A new value must have the length of the
old one in each form, so that no length field of the frame changes.
"""

import re
from collections.abc import Callable
from enum import Enum
from typing import Final, NamedTuple

# RFC 7541, appendix B: the codes of the characters in our identifiers.
_HUFFMAN_CODES: Final = {
    **{char: format(code, "05b") for code, char in enumerate("012")},
    **{char: format(0x19 + code, "06b") for code, char in enumerate("3456789")},
    "-": "010110",
    ".": "010111",
    "c": "00100",
    "i": "00110",
    "m": "101001",
    "s": "01000",
    "u": "101101",
}


class LengthChangeError(ValueError):
    """The new value is longer or shorter than the old one."""


class Form(Enum):
    """How a frame has the characters of an identifier."""

    TEXT = "text"
    HUFFMAN = "huffman"
    # Two digits in a byte, the first in the low half.
    SWAPPED_DIGITS = "swapped digits"
    # The value is a string of hexadecimal digits.
    BYTES = "bytes"


class Place(NamedTuple):
    """Where a frame has an identifier."""

    form: Form
    old: str
    frame_length: int
    first_bit: int


def find_places(frame: bytes, form: Form, value: str) -> list[Place]:
    """Return each place where the frame has the value in this form."""
    return [
        Place(form, value, len(frame), first_bit)
        for first_bit in _FINDERS[form](frame, value)
    ]


def make_mask(place: Place, new: str) -> int:
    """Return the bits of the frame to invert so that it has the new value.

    The number has the bits of the whole frame, so the masks of several places
    combine with "exclusive or".

    Raises:
        LengthChangeError: The two values have different lengths.
    """
    encode = _ENCODERS[place.form]
    old_bits, new_bits = encode(place.old), encode(new)
    if len(old_bits) != len(new_bits):
        raise LengthChangeError(f"{place.form.value}: {place.old!r}, {new!r}")
    difference = int(old_bits, 2) ^ int(new_bits, 2)
    end = place.frame_length * 8
    mask = difference << (end - place.first_bit - len(old_bits))
    if place.form is Form.SWAPPED_DIGITS:
        digits = mask.to_bytes(place.frame_length).hex()
        mask = int(_swap_digits(digits), 16)
    return mask


def apply_mask(frame: bytes, mask: int) -> bytes:
    """Return the frame with the bits of the mask inverted."""
    return (int.from_bytes(frame) ^ mask).to_bytes(len(frame))


def _swap_digits(digits: str) -> str:
    swapped = bytearray(len(digits))
    swapped[0::2] = digits[1::2].encode()
    swapped[1::2] = digits[0::2].encode()
    return swapped.decode()


def _encode_text(value: str) -> str:
    return "".join(format(byte, "08b") for byte in value.encode("ascii"))


def _encode_huffman(value: str) -> str:
    return "".join(_HUFFMAN_CODES[char] for char in value)


def _encode_digits(value: str) -> str:
    return "".join(format(int(digit, 16), "04b") for digit in value)


def _find_text(frame: bytes, value: str) -> list[int]:
    return _find_bytes(frame, value.encode("ascii").hex())


def _find_bytes(frame: bytes, value: str) -> list[int]:
    pattern = re.escape(bytes.fromhex(value))
    return [match.start() * 8 for match in re.finditer(pattern, frame)]


def _find_huffman(frame: bytes, value: str) -> list[int]:
    bits = format(int.from_bytes(frame), f"0{len(frame) * 8}b")
    return [
        match.start() for match in re.finditer(_encode_huffman(value), bits)
    ]


def _find_swapped_digits(frame: bytes, value: str) -> list[int]:
    digits = _swap_digits(frame.hex())
    return [match.start() * 4 for match in re.finditer(value, digits)]


_FINDERS: Final[dict[Form, Callable[[bytes, str], list[int]]]] = {
    Form.TEXT: _find_text,
    Form.HUFFMAN: _find_huffman,
    Form.SWAPPED_DIGITS: _find_swapped_digits,
    Form.BYTES: _find_bytes,
}
_ENCODERS: Final[dict[Form, Callable[[str], str]]] = {
    Form.TEXT: _encode_text,
    Form.HUFFMAN: _encode_huffman,
    Form.SWAPPED_DIGITS: _encode_digits,
    Form.BYTES: _encode_digits,
}
