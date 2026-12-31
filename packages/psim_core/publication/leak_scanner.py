"""Layer two of the privacy filter: look for real values that stayed.

Layer one changes the fields that the catalogue names. This layer does not
read the catalogue of the fields. It takes the real values of the UE, writes
each one in the codes that a network uses, and looks for them in all labels
and in all bytes (SAD C.9.4, figure C9-3). It changes nothing: a value that it
finds is a gap in the catalogue. The decisions are in ADR-PSIM-057.
"""

import base64
import re
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from ipaddress import IPv6Address
from typing import Final, NamedTuple

from psim_core.model.identifiers import MessageKey
from psim_core.model.message_detail import DetailNode, MessageDetail
from psim_core.model.privacy_rules import ValueKind
from psim_core.publication.false_times import find_times
from psim_core.publication.false_values import parse_address
from psim_core.publication.real_values import RealValue

# A value that says less can be there by chance. Its longest row of one digit
# does not count: a message has long rows of zeros. Some networks give the
# TMSIs 0xc0000001, 0xc0000002 and so on, and `c000000c` also starts an AVP
# of Diameter with 12 bytes.
_CLEAR_DIGITS: Final = 6
_CLEAR_BITS: Final = 20
# Rows for the UEs of the whole trace, which can have thousands of them.
_CLEAR_DIGITS_OF_OTHERS: Final = 11
_TOKEN_LENGTH: Final = 7
_NUMBER_BITS: Final = 28
_CLEAR_NUMBER: Final = 100_000
_NAME_LENGTH: Final = 6
_KEY_BYTES: Final = 8

_IMSI_LEAST: Final = 14
_DEVICE_DIGITS: Final = 14
_SHOWN_DEVICE_DIGITS: Final = 10
_PHONE_TAIL: Final = 9
# An IPv6 network of a UE has this many bytes, and the UE chooses the rest.
_PREFIX_BYTES: Final = 8

# A date this near to the trace is a real one, because all false times are
# at least one year earlier. A number needs a smaller range: it can look like
# a time by chance.
_NEAR_DATE: Final = timedelta(days=180)
_NEAR_NUMBER: Final = timedelta(days=1)

_EQUAL_RUN: Final = re.compile(r"(.)\1*")
_DIGIT_RUN: Final = re.compile(r"[0-9]{7,}")
_HEX_RUN: Final = re.compile(r"[0-9a-f]{8,}")
_BIT_DRAWING: Final = re.compile(r"[01][01 ]{26,}[01]")
_BASE64_RUN: Final = re.compile(r"[A-Za-z0-9+/_-]{16,}")
_URL_ALPHABET: Final = str.maketrans("-_", "+/")


class Leak(NamedTuple):
    """A real value in a message. It says where, and never which value."""

    key: MessageKey
    kind: ValueKind
    # The nearest field of the dissector, when there is one.
    field: str | None
    # `label`, `summary`, or the first byte in a block.
    place: str


@dataclass(frozen=True, slots=True)
class _Hit:
    kind: ValueKind
    start: int = 0


class _Forms:
    """All ways to write the values."""

    def __init__(self) -> None:
        # Digits by their number, in a text or in half bytes.
        self.digits: dict[int, dict[str, ValueKind]] = {}
        # A text that must not be a part of a longer word or number.
        self.words: dict[str, ValueKind] = {}
        # A text that is clear in each place.
        self.parts: dict[str, ValueKind] = {}
        self.bits: dict[str, ValueKind] = {}
        self.data: dict[bytes, ValueKind] = {}

    def add(self, value: RealValue) -> None:
        """Add each form of a value of this UE, or of the network."""
        text, kind = value.text, value.kind
        match kind:
            case ValueKind.SUBSCRIBER:
                self._add_subscriber(text, kind)
            case ValueKind.PHONE_NUMBER:
                self._add_digits(text.removeprefix("+"), kind)
                self._add_digits(text[-_PHONE_TAIL:], kind)
            case ValueKind.DEVICE:
                self._add_device(text[:_DEVICE_DIGITS], kind)
            case ValueKind.TEMPORARY_ID if text.isdecimal():
                self._add_number(int(text), 32, kind)
            case ValueKind.CELL if value.bits is not None:
                self._add_cell(int(text), value.bits, kind)
            case ValueKind.UE_ADDRESS | ValueKind.NODE_ADDRESS:
                self._add_address(text, kind)
            case ValueKind.NODE_NAME:
                self._add_name(text.lower(), kind)
            case ValueKind.CONCEALED_SUBSCRIBER | ValueKind.KEY:
                self._add_data(text, kind)
            case _:
                # A longer text is there with the values inside it.
                pass

    def add_other(self, value: RealValue) -> None:
        """Add only the form that no other number has by chance."""
        text = value.text.removeprefix("+")
        if value.kind is ValueKind.DEVICE:
            text = text[:_DEVICE_DIGITS]
        elif value.kind not in {ValueKind.SUBSCRIBER, ValueKind.PHONE_NUMBER}:
            return
        if len(text) >= _CLEAR_DIGITS_OF_OTHERS:
            self._add_digits(text, value.kind)

    def _add_subscriber(self, text: str, kind: ValueKind) -> None:
        self._add_digits(text, kind)
        if not text.isdecimal() or len(text) < _IMSI_LEAST:
            return
        # The MSIN, for an MNC with two and with three digits.
        self._add_digits(text[5:], kind)
        self._add_digits(text[6:], kind)
        bits = f"{int(text):b}"
        if _count_clear(bits) >= _CLEAR_BITS:
            self.bits.setdefault(bits, kind)

    def _add_digits(self, text: str, kind: ValueKind) -> None:
        if not (text.isascii() and text.isdecimal()):
            return
        if _count_clear(text) >= _CLEAR_DIGITS:
            self.digits.setdefault(len(text), {}).setdefault(text, kind)
        elif len(text) >= _TOKEN_LENGTH and text.strip("0"):
            self.words.setdefault(text, kind)

    def _add_device(self, text: str, kind: ValueKind) -> None:
        self._add_digits(text, kind)
        shown = text[:_SHOWN_DEVICE_DIGITS]
        if len(text) == _DEVICE_DIGITS and _count_clear(shown) >= _CLEAR_DIGITS:
            # A network can set the bits of the last four digits.
            masked = f"{shown}ffff"
            data = bytes.fromhex(masked)
            self.parts.setdefault(masked, kind)
            self.data.setdefault(data, kind)
            self.data.setdefault(_swap_half_bytes(data), kind)

    def _add_cell(self, number: int, length: int, kind: ValueKind) -> None:
        self._add_number(number, length, kind)
        if number and length >= _NUMBER_BITS:
            # No other number has 7 or 9 hexadecimal digits, so a small ID
            # is clear in this form.
            written = f"{number:0{(length + 3) // 4}x}"
            self.words.setdefault(written, kind)
            self.words.setdefault(f"0x{written}", kind)
            if number >= _CLEAR_NUMBER:
                self.words.setdefault(str(number), kind)

    def _add_number(self, number: int, length: int, kind: ValueKind) -> None:
        bits = f"{number:0{length}b}"
        if length < _NUMBER_BITS or len(bits.strip("0")) < _CLEAR_BITS:
            # A TEID or a counter can have the same small number.
            return
        if _count_clear(bits) >= _CLEAR_BITS:
            self.bits.setdefault(bits, kind)
            self.parts.setdefault(f"{number:0{(length + 3) // 4}x}", kind)
        self.words.setdefault(f"0x{number:x}", kind)
        self.words.setdefault(str(number), kind)

    def _add_address(self, text: str, kind: ValueKind) -> None:
        address, _ = parse_address(text)
        if address is None or address.is_unspecified:
            return
        self.words.setdefault(str(address), kind)
        self.data.setdefault(address.packed, kind)
        if not isinstance(address, IPv6Address):
            return
        self.words.setdefault(address.exploded, kind)
        prefix = address.packed[:_PREFIX_BYTES]
        if kind is ValueKind.UE_ADDRESS and not address.is_link_local:
            self.data.setdefault(prefix, kind)
            groups = address.exploded.split(":")[:4]
            short = ":".join(f"{int(group, 16):x}" for group in groups)
            self.parts.setdefault(f"{short}:", kind)
            self.parts.setdefault(f"{':'.join(groups)}:", kind)

    def _add_name(self, name: str, kind: ValueKind) -> None:
        # Without a dot or a digit it can be a common word.
        if len(name) < _NAME_LENGTH or name.replace("-", "").isalpha():
            return
        self.words.setdefault(name, kind)
        labels = name.split(".")
        if len(labels) > 1 and all(0 < len(item) < 64 for item in labels):  # noqa: PLR2004 - the limit of the DNS
            # The code of the DNS: each part with its length before it.
            data = b"".join(
                bytes([len(item)]) + item.encode() for item in labels
            )
            self.data.setdefault(data, kind)

    def _add_data(self, text: str, kind: ValueKind) -> None:
        try:
            data = bytes.fromhex(text.removeprefix("0x"))
        except ValueError:
            return
        if len(data) >= _KEY_BYTES and any(data):
            self.data.setdefault(data, kind)


class LeakScanner:
    """Look for the real values of one pack."""

    def __init__(
        self,
        values: Iterable[RealValue],
        others: Iterable[RealValue] = (),
        period: tuple[int, int] | None = None,
    ) -> None:
        """Write each value in all its forms.

        Args:
            values: The values of the UE, and what layer one replaced.
            others: The values of the other UEs of the trace. Only their long
                numbers count: a short one is there by chance.
            period: The real times of the first and the last message, in
                nanoseconds. Without them, the scan does not look for dates.
        """
        forms = _Forms()
        for value in values:
            forms.add(value)
        for value in others:
            forms.add_other(value)
        self._forms = forms
        self._words = _compile(forms.words, is_bounded=True)
        self._parts = _compile(forms.parts, is_bounded=False)
        self._period = period and (
            _read_moment(period[0]),
            _read_moment(period[1]),
        )

    def scan(self, detail: MessageDetail) -> list[Leak]:
        """Return each place of a message that has a real value.

        One value can be in many nodes, so a field is there once for each
        kind.
        """
        leaks: dict[tuple[str | None, ValueKind], Leak] = {}

        def add(field: str | None, kind: ValueKind, place: str) -> None:
            leak = Leak(detail.key, kind, field, place)
            leaks.setdefault((field, kind), leak)

        for text in _list_texts(detail):
            for kind in self.scan_text(text):
                add(None, kind, "summary")
        nodes = list(_iterate_nodes(detail.carrier + detail.tree, None))
        for node, field in nodes:
            for kind in self.scan_text(node.label):
                add(field, kind, "label")
        for source in detail.sources:
            for hit in self._scan_bytes(source.data):
                field = _find_field(nodes, source.id, hit.start)
                add(field, hit.kind, f"byte {hit.start} of block {source.id}")
        return list(leaks.values())

    def scan_text(self, text: str) -> list[ValueKind]:
        """Return the kind of each real value in a text."""
        return _list_kinds(self._scan_text(text))

    def scan_bytes(self, data: bytes) -> list[ValueKind]:
        """Return the kind of each real value in a row of bytes."""
        return _list_kinds(self._scan_bytes(data))

    def _scan_text(self, text: str) -> Iterator[_Hit]:
        yield from self._scan_characters(text)
        lower = text.lower()
        for match in _HEX_RUN.finditer(lower):
            run = match[0]
            data = bytes.fromhex(run[: len(run) // 2 * 2])
            yield from _move(self._scan_codes(data), match.start())
        for match in _BIT_DRAWING.finditer(text):
            drawing = match[0].replace(" ", "")
            for bits, kind in self._forms.bits.items():
                if bits in drawing:
                    yield _Hit(kind, match.start())

    def _scan_bytes(self, data: bytes) -> Iterator[_Hit]:
        yield from self._scan_codes(data)
        # One byte is one character, so the places are the same.
        yield from self._scan_text(data.decode("latin-1"))

    def _scan_characters(self, text: str) -> Iterator[_Hit]:
        """Look for values as a person writes them, and in Base64."""
        lower = text.lower()
        for pattern, kinds in (
            (self._words, self._forms.words),
            (self._parts, self._forms.parts),
        ):
            if pattern is not None:
                for match in pattern.finditer(lower):
                    yield _Hit(kinds[match[0]], match.start())
        yield from self._scan_digits(text)
        yield from self._scan_times(text)
        for match in _BASE64_RUN.finditer(text):
            for data in _decode_base64(match[0]):
                yield from _move(self._scan_codes(data), match.start())
                yield from _move(
                    self._scan_digits(data.decode("latin-1")), match.start()
                )

    def _scan_digits(self, text: str) -> Iterator[_Hit]:
        for match in _DIGIT_RUN.finditer(text):
            run = match[0]
            for size, kinds in self._forms.digits.items():
                for start in range(len(run) - size + 1):
                    kind = kinds.get(run[start : start + size])
                    if kind is not None:
                        yield _Hit(kind, match.start() + start)

    def _scan_codes(self, data: bytes) -> Iterator[_Hit]:
        """Look for values as a protocol writes them."""
        for real, kind in self._forms.data.items():
            place = data.find(real)
            if place >= 0:
                yield _Hit(kind, place)
        plain = data.hex()
        for row in (plain, _swap_half_bytes(data).hex()):
            for hit in self._scan_digits(row):
                yield _Hit(hit.kind, hit.start // 2)
        if self._forms.bits and data:
            row = f"{int.from_bytes(data):0{8 * len(data)}b}"
            for bits, kind in self._forms.bits.items():
                place = row.find(bits)
                if place >= 0:
                    yield _Hit(kind, place // 8)

    def _scan_times(self, text: str) -> Iterator[_Hit]:
        if self._period is None:
            return
        first, last = self._period
        for found in find_times(text):
            near = _NEAR_DATE if found.is_date else _NEAR_NUMBER
            if first - near <= found.moment <= last + near:
                yield _Hit(ValueKind.ABSOLUTE_TIME, found.start)


def _count_clear(text: str) -> int:
    """Return how many characters are not in the longest row of one."""
    return len(text) - max(
        (len(match[0]) for match in _EQUAL_RUN.finditer(text)), default=0
    )


def _swap_half_bytes(data: bytes) -> bytes:
    return bytes((byte & 0x0F) << 4 | byte >> 4 for byte in data)


def _compile(
    texts: Mapping[str, ValueKind], *, is_bounded: bool
) -> re.Pattern[str] | None:
    if not texts:
        return None
    choices = "|".join(
        re.escape(text) for text in sorted(texts, key=len, reverse=True)
    )
    if is_bounded:
        return re.compile(rf"(?<![0-9a-z])(?:{choices})(?![0-9a-z])")
    return re.compile(choices)


def _decode_base64(run: str) -> Iterator[bytes]:
    """Decode a row of characters. Its first ones can be of another word."""
    text = run.translate(_URL_ALPHABET)
    for start in range(4):
        part = text[start:]
        # One character alone after the groups of four has no whole byte.
        size = len(part) - (len(part) % 4 == 1)
        part = part[:size]
        yield base64.b64decode(part + "=" * (-size % 4))


def _move(hits: Iterable[_Hit], start: int) -> Iterator[_Hit]:
    """Say where the longer text starts: the code has other places."""
    for hit in hits:
        yield _Hit(hit.kind, start)


def _list_kinds(hits: Iterable[_Hit]) -> list[ValueKind]:
    return list(dict.fromkeys(hit.kind for hit in hits))


def _list_texts(detail: MessageDetail) -> Iterator[str]:
    """Return the texts of a message that are not in its tree."""
    for text in (
        *detail.summary.model_dump().values(),
        *(source.name for source in detail.sources),
        *(source.note for source in detail.sources),
        detail.frame.capture_point,
        detail.cipher_note,
    ):
        if text is not None:
            yield text


def _iterate_nodes(
    nodes: Iterable[DetailNode], field: str | None
) -> Iterator[tuple[DetailNode, str | None]]:
    """Return each node with its field, or with the field around it."""
    for node in nodes:
        own = node.field or field
        yield node, own
        yield from _iterate_nodes(node.children or (), own)


def _find_field(
    nodes: Iterable[tuple[DetailNode, str | None]], source: int, place: int
) -> str | None:
    """Return the field with the fewest bytes around a place."""
    found = [
        (node.length, index, field)
        for index, (node, field) in enumerate(nodes)
        if node.source == source
        and node.offset is not None
        and node.length is not None
        and node.offset <= place < node.offset + node.length
    ]
    return min(found)[2] if found else None


def _read_moment(ts: int) -> datetime:
    return datetime.fromtimestamp(ts // 1_000_000_000, UTC)
