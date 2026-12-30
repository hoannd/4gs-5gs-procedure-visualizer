"""From the text of a value to its false value, in each form that it has.

A label and the bytes of a message write one identifier in different forms.
This module reads the text of the label, asks the mapper for the false value,
and returns each form in pairs: the real one, and what takes its place.
"""

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from ipaddress import (
    IPv4Address,
    IPv6Address,
    ip_address,
    ip_interface,
)
from typing import Final

from psim_core.model.errors import InputDataError
from psim_core.model.privacy_rules import (
    PrivacyRules,
    TextDigits,
    TextForm,
    ValueKind,
)
from psim_core.publication.false_times import (
    find_times,
    shift_ntp_time,
    shift_times,
)
from psim_core.publication.pseudonyms import PseudonymMapper
from psim_core.publication.real_values import RealValue

REMOVED_TEXT: Final = "[removed]"

_TEMPORARY_ID_BITS: Final = 32
# The type and the serial number of a device.
_SERIAL_DIGITS: Final = 14
_DIGITS: Final = re.compile(r"[0-9]+")
_HEX_NUMBER: Final = re.compile(r"0x([0-9a-fA-F]+)")
_MASKED_DEVICE: Final = re.compile(r"[0-9]{10}[fF]{4}[0-9]{2}")
_ADDRESS_HEX: Final = re.compile(r"(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{32})")
_HEX_DIGITS: Final = re.compile(r"[0-9a-fA-F]+")
_PORT: Final = re.compile(r":[0-9]+$")
_NTP_LABEL: Final = re.compile(r"([0-9a-f]{8}) \(")


@dataclass(frozen=True, slots=True)
class FalseValue:
    """The pairs of one value: the real form, and the false form."""

    texts: Mapping[str, str] = field(default_factory=dict)
    # Digits that the bytes can hold in half bytes.
    digits: tuple[str, str] | None = None
    # A number as a row of `0` and `1`.
    bits: tuple[str, str] | None = None
    data: tuple[bytes, bytes] | None = None


@dataclass(frozen=True, slots=True)
class ValueHints:
    """What the fields around a value say about it."""

    # The MCC and the MNC, for an MSIN.
    network: str | None = None
    # The number of bits of the ID of a cell or a station.
    bits: int | None = None
    is_hexadecimal: bool = False


NO_HINTS: Final = ValueHints()


@dataclass(frozen=True, slots=True)
class TextSpan:
    """One value inside a longer text."""

    start: int
    end: int
    false: str
    # The value with the words that show what it is, such as the prefix of a
    # SUPI. It is clear enough to find the same value in other labels.
    whole: tuple[str, str]


class FalseValueReader:
    """Make the false values for the texts of one pack.

    It remembers each pair. Two real values with one false value would look
    like one subscriber, so the pack must stop (ADR-PSIM-054).
    """

    def __init__(
        self,
        mapper: PseudonymMapper,
        rules: PrivacyRules,
        *,
        known_devices: frozenset[str] = frozenset(),
        ue_addresses: frozenset[str] = frozenset(),
    ) -> None:
        """Take what the filter learned from the whole pack.

        Args:
            mapper: The mapper with the secret of the trace.
            rules: The catalogue.
            known_devices: The full IMEISVs of the pack.
            ue_addresses: The addresses of the UEs. A field for the address
                of a node can hold one of them too.
        """
        self._mapper = mapper
        self._known_devices = known_devices
        self._ue_addresses = ue_addresses
        self._forms = [(re.compile(item.pattern), item) for item in rules.texts]
        self._real_values: dict[tuple[ValueKind, str], str] = {}
        self._seen: dict[RealValue, None] = {}
        self._time_shift = mapper.compute_time_shift()
        self._readers: dict[
            ValueKind, Callable[[str, ValueHints], FalseValue | None]
        ] = {
            ValueKind.SUBSCRIBER: self._read_subscriber,
            ValueKind.CONCEALED_SUBSCRIBER: self._read_concealed,
            ValueKind.PHONE_NUMBER: self._read_phone_number,
            ValueKind.DEVICE: self._read_device,
            ValueKind.TEMPORARY_ID: self._read_temporary_id,
            ValueKind.CELL: self._read_cell,
            ValueKind.UE_ADDRESS: self._read_ue_address,
            ValueKind.NODE_ADDRESS: self._read_node_address,
            ValueKind.NODE_NAME: self._read_node_name,
            ValueKind.ABSOLUTE_TIME: self._read_time,
        }

    def shift_frame_time(self, ts: int) -> int:
        """Return the false time of a frame, in nanoseconds."""
        return ts - self._time_shift * 1_000_000_000

    def list_real_values(self) -> tuple[RealValue, ...]:
        """Return each real value that got a false one until now."""
        return tuple(self._seen)

    def read(
        self, kind: ValueKind, text: str, hints: ValueHints = NO_HINTS
    ) -> FalseValue | None:
        """Return the false value of a text that is one value.

        Returns:
            `None` when the text does not have the form of its kind. Then the
            caller removes the value.

        Raises:
            InputDataError: Another real value has the same false value.
        """
        reader = self._readers.get(kind)
        return reader(text, hints) if reader else None

    def find_spans(self, text: str) -> list[TextSpan]:
        """Return the values inside a longer text, from left to right."""
        found: list[tuple[int, int, str, tuple[int, int]]] = []
        for pattern, form in self._forms:
            for match in pattern.finditer(text):
                start, end = match.span("value")
                if any(
                    start < last and first < end for first, last, *_ in found
                ):
                    continue
                value = self._read_match(match, form)
                real = match["value"]
                false = REMOVED_TEXT if value is None else value.texts[real]
                found.append((start, end, false, match.span()))
        found.sort()

        def rewrite(place: tuple[int, int]) -> str:
            # The words around one value can have another value in them.
            index, stop = place
            parts = []
            for start, end, false, _ in found:
                if index <= start and end <= stop:
                    parts += [text[index:start], false]
                    index = end
            return "".join([*parts, text[index:stop]])

        return [
            TextSpan(start, end, false, (text[slice(*place)], rewrite(place)))
            for start, end, false, place in found
        ]

    def _read_match(
        self, match: re.Match[str], form: TextForm
    ) -> FalseValue | None:
        groups = match.groupdict()
        network = None
        if "country" in groups:
            network = groups["country"] + groups["network"]
        hints = ValueHints(
            network=network,
            bits=form.bits,
            is_hexadecimal=form.digits is TextDigits.HEXADECIMAL
            or form.kind is ValueKind.CELL,
        )
        return self.read(form.kind, groups["value"], hints)

    def _read_subscriber(
        self, text: str, hints: ValueHints
    ) -> FalseValue | None:
        if not _DIGITS.fullmatch(text):
            return None
        imsi = (hints.network or "") + text
        false = self._map(
            ValueKind.SUBSCRIBER, imsi, self._mapper.map_subscriber
        )
        return (
            None if false is None else _pair_digits(text, false[-len(text) :])
        )

    def _read_concealed(self, text: str, _: ValueHints) -> FalseValue | None:
        try:
            real = bytes.fromhex(text)
            false = self._mapper.map_concealed_subscriber(real)
        except ValueError, InputDataError:
            return None
        self._remember(ValueKind.CONCEALED_SUBSCRIBER, real.hex(), false.hex())
        written = false.hex()
        if text.isupper():
            written = written.upper()
        return FalseValue({text: written}, data=(real, false))

    def _read_phone_number(self, text: str, _: ValueHints) -> FalseValue | None:
        number = text.removeprefix("+")
        false = self._map(
            ValueKind.PHONE_NUMBER, number, self._mapper.map_phone_number
        )
        if false is None:
            return None
        pair = _pair_digits(number, false)
        return FalseValue(
            {**pair.texts, text: text.replace(number, false)}, pair.digits
        )

    def _read_device(self, text: str, _: ValueHints) -> FalseValue | None:
        if _MASKED_DEVICE.fullmatch(text):
            # Two devices can differ only in the hidden digits, so this value
            # does not decide whether two devices look like one.
            false = self._mapper.map_masked_device(text, self._known_devices)
            return _pair_digits(text, false)
        try:
            mapped = self._mapper.map_device(text)
        except InputDataError:
            return None
        # A new version of the software is still the same device.
        self._remember(
            ValueKind.DEVICE, text[:_SERIAL_DIGITS], mapped[:_SERIAL_DIGITS]
        )
        return _pair_digits(text, mapped)

    def _read_temporary_id(
        self, text: str, hints: ValueHints
    ) -> FalseValue | None:
        real = _read_number(text, is_hexadecimal=hints.is_hexadecimal)
        if real is None:
            return None
        try:
            false = self._mapper.map_temporary_id(real)
        except InputDataError:
            return None
        self._remember(ValueKind.TEMPORARY_ID, str(real), str(false))
        return _pair_numbers(text, real, false, _TEMPORARY_ID_BITS)

    def _read_cell(self, text: str, hints: ValueHints) -> FalseValue | None:
        real = _read_number(text, is_hexadecimal=hints.is_hexadecimal)
        length = hints.bits
        if real is None or length is None:
            return None
        try:
            false = self._mapper.map_cell(real, length)
        except InputDataError:
            return None
        # The map is one to one, so no other cell can have this value.
        self._seen[RealValue(ValueKind.CELL, str(real), length)] = None
        return _pair_numbers(text, real, false, length)

    def _read_ue_address(self, text: str, _: ValueHints) -> FalseValue | None:
        return self._read_address(text, is_ue=True)

    def _read_node_address(self, text: str, _: ValueHints) -> FalseValue | None:
        return self._read_address(text, is_ue=False)

    def _read_address(self, text: str, *, is_ue: bool) -> FalseValue | None:
        address, prefix = parse_address(text)
        if address is None:
            return None
        if address.is_unspecified:
            # It says that there is no address yet.
            return _pair_addresses(text, address, address, prefix)
        is_ue = is_ue or str(address) in self._ue_addresses
        false = self._map_address(address, is_ue=is_ue)
        # One range of false addresses for both kinds would be an error too.
        self._remember(ValueKind.NODE_ADDRESS, str(address), str(false))
        return _pair_addresses(text, address, false, prefix)

    def _map_address(
        self, address: IPv4Address | IPv6Address, *, is_ue: bool
    ) -> IPv4Address | IPv6Address:
        mapper = self._mapper
        # The mapper gives an address of the same version.
        if isinstance(address, IPv4Address):
            return (
                mapper.map_ue_address(address)
                if is_ue
                else mapper.map_node_address(address)
            )
        return (
            mapper.map_ue_address(address)
            if is_ue
            else mapper.map_node_address(address)
        )

    def _read_node_name(self, text: str, _: ValueHints) -> FalseValue | None:
        port = _PORT.search(text)
        name = text[: port.start()] if port else text
        if (
            parse_address(name.strip("[]"))[0] is not None
            or parse_address(text)[0] is not None
        ):
            # An address has its own forms, and the caller looks for them.
            return None
        try:
            false = self._mapper.map_node_name(name)
        except InputDataError:
            return None
        self._remember(ValueKind.NODE_NAME, name.lower(), false)
        pairs = {name: false, text: false + text[len(name) :]}
        return FalseValue(pairs)

    def _read_time(self, text: str, _: ValueHints) -> FalseValue | None:
        times = list(find_times(text))
        if not times:
            # A small number is no time, such as a duration. Other texts have
            # an unknown form.
            return FalseValue({text: text}) if _DIGITS.fullmatch(text) else None
        shift = self._time_shift
        data = shift_ntp_time(times[0].moment, shift)
        false = shift_times(text, shift)
        texts = {text: false}
        label = _NTP_LABEL.match(text)
        if label and bytes.fromhex(label[1]) == data[0]:
            # The dissector shows the bytes too: `eeddfc3e (Dec 29, ...)`.
            texts[text] = data[1].hex() + false[len(label[1]) :]
            texts[label[1]] = data[1].hex()
        return FalseValue(texts, data=data)

    def _map(
        self, kind: ValueKind, real: str, mapping: Callable[[str], str]
    ) -> str | None:
        try:
            false = mapping(real)
        except InputDataError:
            return None
        self._remember(kind, real, false)
        return false

    def _remember(self, kind: ValueKind, real: str, false: str) -> None:
        self._seen[RealValue(kind, real)] = None
        if self._real_values.setdefault((kind, false), real) != real:
            # The values stay out of the message: a log must not have them.
            raise InputDataError(
                f"two values of the kind {kind} have the same false value"
            )


def parse_address(
    text: str,
) -> tuple[IPv4Address | IPv6Address | None, int | None]:
    """Return the address of a text, and the length of its prefix.

    The text can also be the bytes of the address in hexadecimal digits.
    """
    if _ADDRESS_HEX.fullmatch(text):
        return ip_address(bytes.fromhex(text)), None
    try:
        if "/" in text:
            interface = ip_interface(text)
            return interface.ip, interface.network.prefixlen
        return ip_address(text), None
    except ValueError:
        return None, None


def _read_number(text: str, *, is_hexadecimal: bool) -> int | None:
    try:
        if is_hexadecimal:
            return int(text, 16)
        found = _HEX_NUMBER.search(text)
        if found:
            return int(found[1], 16)
        first = _DIGITS.match(text)
        return int(first[0]) if first else None
    except ValueError:
        return None


def _pair_digits(real: str, false: str) -> FalseValue:
    return FalseValue({real: false}, digits=(real, false))


def _pair_numbers(text: str, real: int, false: int, length: int) -> FalseValue:
    """Return each way to write a number, with the widths of the text."""
    texts = {str(real): str(false), f"0x{real:x}": f"0x{false:x}"}
    width = (length + 3) // 4
    widths = {width, 2 * ((width + 1) // 2)}
    widths |= {len(found) for found in _HEX_NUMBER.findall(text)}
    for size in widths:
        texts[f"0x{real:0{size}x}"] = f"0x{false:0{size}x}"
    texts[f"{real:0{width}x}"] = f"{false:0{width}x}"
    if text not in texts and _HEX_DIGITS.fullmatch(text):
        written = f"{false:0{len(text)}x}"
        texts[text] = written.upper() if text.isupper() else written
    bits = (f"{real:0{length}b}", f"{false:0{length}b}")
    return FalseValue(texts, bits=bits)


def _pair_addresses(
    text: str,
    real: IPv4Address | IPv6Address,
    false: IPv4Address | IPv6Address,
    prefix: int | None,
) -> FalseValue:
    texts = {
        str(real): str(false),
        real.packed.hex(): false.packed.hex(),
    }
    if prefix is not None:
        short = ip_interface(f"{false}/{prefix}").network.network_address
        texts[text] = f"{short}/{prefix}"
        texts[str(real)] = str(short)
        false = short
    elif text not in texts:
        # An address of version 6 with other zeros or capital letters.
        texts[text] = str(false)
    return FalseValue(texts, data=(real.packed, false.packed))
