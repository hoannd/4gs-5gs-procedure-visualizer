"""False values that take the place of the identifiers (SAD C.9.4).

A false value depends only on the secret of the trace, the kind of the
identifier and its real value (ADR-PSIM-054). So one IMSI gets one false IMSI
in all packs of a trace, and another one in another trace. There is no table
that leads from a false value back to the real one.

Each method takes the common form of an identifier, not the text of a field.
Two fields with the same common form get the same false value.
"""

import hmac
from collections.abc import Collection
from ipaddress import IPv4Address, IPv6Address
from itertools import count
from typing import Final

from psim_core.model.errors import InputDataError
from psim_core.model.privacy_rules import (
    AddressRanges,
    PrivacyRules,
    ValueKind,
)

SECRET_LENGTH: Final = 32

_LETTERS: Final = "abcdefghijklmnopqrstuvwxyz"
_TAG: Final = b"psim-pseudonym-v1"
_SHORT_NETWORK: Final = 5
_LONG_NETWORK: Final = 6
_SUBSCRIBER_MAX: Final = 15
_PHONE_NUMBER_MAX: Final = 15
_LONG_COUNTRY_CODE: Final = 3
# The type and the serial number of a device, without the digits that follow.
_DEVICE_DIGITS: Final = 14
_IMEI_DIGITS: Final = 15
_IMEISV_DIGITS: Final = 16
# The last four digits of the serial number, which a network can hide.
_HIDDEN: Final = slice(10, 14)
_HIDDEN_SIGNS: Final = "ffff"
_VISIBLE: Final = _IMEISV_DIGITS - len(_HIDDEN_SIGNS)
_TEMPORARY_ID_BITS: Final = 32
# The false times are one to ten years before the real ones.
_YEAR_SECONDS: Final = 365 * 24 * 60 * 60
_YEARS: Final = 9


class PseudonymMapper:
    """Make the false values of one trace."""

    def __init__(
        self, secret: bytes, rules: PrivacyRules, networks: Collection[str]
    ) -> None:
        """Take the secret of the trace.

        Args:
            secret: The random bytes of this trace.
            rules: The catalogue, with the ranges of the false addresses.
            networks: The PLMNs of the trace: the MCC and then the MNC. An
                IMSI does not say how long its MNC is.

        Raises:
            InputDataError: The secret or a PLMN has a wrong length.
        """
        if len(secret) != SECRET_LENGTH:
            raise InputDataError("the secret of the trace has a wrong length")
        for network in networks:
            _check_digits(network, "PLMN", _SHORT_NETWORK, _LONG_NETWORK)
        self._secret = secret
        self._addresses = rules.false_addresses
        self._country_codes = frozenset(rules.short_country_codes)
        self._networks = frozenset(networks)

    def map_subscriber(self, imsi: str) -> str:
        """Return a false IMSI with the same PLMN and the same length.

        An SUPI, an MSIN and an SUCI without protection have an IMSI in them.
        The caller builds this IMSI and takes the digits that it needs.
        """
        _check_digits(imsi, "IMSI", _SHORT_NETWORK + 1, _SUBSCRIBER_MAX)
        return self._replace_digits(
            ValueKind.SUBSCRIBER, imsi, self._find_network_length(imsi)
        )

    def map_concealed_subscriber(self, output: bytes) -> bytes:
        """Return false bytes for the output of a protection scheme.

        Raises:
            InputDataError: There are no bytes.
        """
        if not output:
            raise InputDataError("a concealed identifier has no bytes")
        false = b""
        # A digest has 32 bytes, and an output can be longer.
        while len(false) < len(output):
            block = str(len(false)).encode()
            false += self._digest(ValueKind.CONCEALED_SUBSCRIBER, output, block)
        return false[: len(output)]

    def map_phone_number(self, number: str) -> str:
        """Return a false number with the same country code.

        Args:
            number: The full number of E.164, without `+`.
        """
        _check_digits(number, "phone number", 1, _PHONE_NUMBER_MAX)
        kept = self._find_country_length(number)
        return self._replace_digits(ValueKind.PHONE_NUMBER, number, kept)

    def map_device(self, number: str) -> str:
        """Return a false IMEI or IMEISV with the same length.

        Args:
            number: 14 digits without the check digit, 15 digits of an IMEI,
                or 16 digits of an IMEISV. The first 14 digits are the common
                form, so all three forms of a device agree.
        """
        _check_digits(number, "device", _DEVICE_DIGITS, _IMEISV_DIGITS)
        real = number[:_DEVICE_DIGITS]
        false = self._replace_digits(ValueKind.DEVICE, real, 0)
        if len(number) == _IMEI_DIGITS:
            return false + _compute_check_digit(false)
        if len(number) == _IMEISV_DIGITS:
            # The software version is not a part of the common form.
            draw = self._compute(ValueKind.DEVICE, b"version", real.encode())
            return f"{false}{draw % 100:02}"
        return false

    def map_masked_device(
        self, digits: str, known_devices: Collection[str]
    ) -> str:
        """Return a false IMEISV with the same four hidden digits.

        Args:
            digits: 16 hexadecimal digits. The network set all bits of four
                of them, so each of the four is `f`.
            known_devices: The full IMEISVs of the trace. The false value
                follows the one that fits, so a person sees one device.

        Raises:
            InputDataError: The value is not an IMEISV.
        """
        if digits[_HIDDEN].lower() != _HIDDEN_SIGNS:
            # Nothing is hidden, so no digit may stay.
            return self.map_device(digits)
        visible = _cut_hidden_digits(digits)
        _check_digits(visible, "masked IMEISV", _VISIBLE, _VISIBLE)
        fitting = {
            device
            for device in known_devices
            if len(device) == _IMEISV_DIGITS
            and _cut_hidden_digits(device) == visible
        }
        # Without one clear device, the hidden digits stay unknown.
        filled = f"{visible[: _HIDDEN.start]}0000{visible[_HIDDEN.start :]}"
        false = self.map_device(fitting.pop() if len(fitting) == 1 else filled)
        return false[: _HIDDEN.start] + digits[_HIDDEN] + false[_HIDDEN.stop :]

    def map_temporary_id(self, number: int) -> int:
        """Return a false M-TMSI or 5G-TMSI.

        Raises:
            InputDataError: The number has more than 32 bits.
        """
        size = 1 << _TEMPORARY_ID_BITS
        if not 0 <= number < size:
            raise InputDataError("a temporary ID has 32 bits")
        value = str(number).encode()
        return self._draw(ValueKind.TEMPORARY_ID, value, number, size)

    def map_cell(self, number: int, length: int) -> int:
        """Return a false ID of a cell or a station.

        Two IDs that start with the same bits get false IDs that start with
        the same number of same bits. So the cells of a station stay
        together, and they stay with the ID of their station.

        Args:
            number: The bits of the ID as a number, the first bit on the left.
            length: The number of bits.

        Raises:
            InputDataError: The number does not fit into the length.
        """
        if length < 1 or not 0 <= number < 1 << length:
            raise InputDataError("the ID of a cell does not fit its length")
        bits = f"{number:0{length}b}"
        false = 0
        for index, bit in enumerate(bits):
            before = bits[:index].encode()
            flip = self._compute(ValueKind.CELL, before) & 1
            false = false << 1 | int(bit) ^ flip
        return false

    def map_ue_address[A: (IPv4Address, IPv6Address)](self, address: A) -> A:
        """Return a false address from the range of the UEs."""
        return self._map_address(
            ValueKind.UE_ADDRESS, address, self._addresses.ue
        )

    def map_node_address[A: (IPv4Address, IPv6Address)](self, address: A) -> A:
        """Return a false address from the range of the nodes."""
        return self._map_address(
            ValueKind.NODE_ADDRESS, address, self._addresses.node
        )

    def map_node_name(self, name: str) -> str:
        """Return a false name with the same length and the same dots.

        The Topology Map has addresses and no names of machines, so its name
        for the node is not known here. Upper and lower case are one name.

        Raises:
            InputDataError: The text has no letter or digit.
        """
        if not any(char.isalnum() for char in name):
            raise InputDataError("a name of a node has letters or digits")
        value = name.lower().encode()
        for attempt in count():
            draws = b"".join(
                self._digest(
                    ValueKind.NODE_NAME, value, f"{attempt}.{block}".encode()
                )
                for block in range(len(name) // 32 + 1)
            )
            false = "".join(
                _LETTERS[draw % len(_LETTERS)] if char.isalnum() else char
                for char, draw in zip(name, draws, strict=False)
            )
            if false != name.lower():
                return false
        raise AssertionError

    def compute_time_shift(self) -> int:
        """Return how many seconds all times of the trace move back.

        A whole number of seconds keeps the nanoseconds between two frames,
        and a value that has only seconds moves by the same step.
        """
        draw = self._compute(ValueKind.ABSOLUTE_TIME, b"shift")
        return _YEAR_SECONDS + draw % (_YEARS * _YEAR_SECONDS)

    def _map_address[A: (IPv4Address, IPv6Address)](
        self, kind: ValueKind, address: A, ranges: AddressRanges
    ) -> A:
        network = ranges.get_network(address.version)
        first = int(network.network_address)
        offset = self._draw(
            kind, address.packed, int(address) - first, network.num_addresses
        )
        return type(address)(first + offset)

    def _replace_digits(self, kind: ValueKind, number: str, kept: int) -> str:
        real = number[kept:]
        value = self._draw(kind, number.encode(), int(real), 10 ** len(real))
        return f"{number[:kept]}{value:0{len(real)}}"

    def _draw(self, kind: ValueKind, value: bytes, real: int, size: int) -> int:
        """Return a number below `size` that is not the real one."""
        for attempt in count():
            number = self._compute(kind, value, str(attempt).encode()) % size
            if number != real:
                return number
        raise AssertionError

    def _compute(self, kind: ValueKind, *parts: bytes) -> int:
        return int.from_bytes(self._digest(kind, *parts))

    def _digest(self, kind: ValueKind, *parts: bytes) -> bytes:
        data = b"\0".join((_TAG, kind.encode(), *parts))
        return hmac.digest(self._secret, data, "sha256")

    def _find_network_length(self, imsi: str) -> int:
        """Return the number of digits of the PLMN.

        Without a clear answer, the MNC has two digits: then the filter
        changes a digit too many, and shows no digit of the subscriber.
        """
        if (
            imsi[:_LONG_NETWORK] in self._networks
            and imsi[:_SHORT_NETWORK] not in self._networks
            and len(imsi) > _LONG_NETWORK
        ):
            return _LONG_NETWORK
        return _SHORT_NETWORK

    def _find_country_length(self, number: str) -> int:
        # No country code starts with 0, so this is not a full number.
        if number.startswith("0"):
            return 0
        length = next(
            (size for size in (1, 2) if number[:size] in self._country_codes),
            _LONG_COUNTRY_CODE,
        )
        return length if len(number) > length else 0


def _check_digits(text: str, name: str, least: int, most: int) -> None:
    # The value stays out of the message: a log must not have it.
    if not (text.isascii() and text.isdigit() and least <= len(text) <= most):
        raise InputDataError(f"a {name} has {least} to {most} digits")


def _cut_hidden_digits(digits: str) -> str:
    return digits[: _HIDDEN.start] + digits[_HIDDEN.stop :]


def _compute_check_digit(digits: str) -> str:
    """Return the last digit of an IMEI, with the formula of Luhn."""
    total = 0
    for index, digit in enumerate(reversed(digits)):
        number = int(digit) * (2 if index % 2 == 0 else 1)
        total += number // 10 + number % 10
    return str(-total % 10)
