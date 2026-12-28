"""The two lab traces, and the identifiers that each copy of them changes.

A site is one lab network with its own addresses. A session is one run of a
source trace, with its own subscriber. The sessions of a site follow each other
in time, as if the lab started again.
"""

from collections.abc import Callable
from dataclasses import dataclass
from itertools import product
from typing import Final

from identifier_forms import Form

SITE_COUNT: Final = 20
# 9 digits of the IMSI with 3 values each, for two sources, but the IMEI has
# only 10^4 values.
MAX_SESSIONS: Final = 3**9 // 2 - 1

_IMSI: Final = "001010000000001"
_MSIN_LENGTH: Final = 10
_IMEI_DIGITS: Final = 4

# The type of the identity, then PLMN, MME or AMF, and at the end the TMSI. The
# four bytes of the TMSI alone are also in frames without it.
_4G_GUTI: Final = "f600f110000201c0000010"
_5G_GUTI: Final = "f200f110020040c0000006"

type Rule = tuple[Form, str, str]


@dataclass(frozen=True, slots=True)
class Source:
    """One lab trace with the rules for its copies."""

    name: str
    path: str
    # From the number of a site to the changes of the addresses.
    list_address_rules: Callable[[int], list[Rule]]
    # From the number of a session to the changes of the subscriber.
    list_subscriber_rules: Callable[[int], list[Rule]]


def _write_in_base_3(value: int, length: int) -> str:
    # HPACK writes the digits 0, 1 and 2 with 5 bits and the others with 6.
    digits = ""
    for _ in range(length):
        value, digit = divmod(value, 3)
        digits = str(digit) + digits
    return digits


def _make_imsi(number: int) -> str:
    # The first subscriber keeps the IMSI of the lab.
    return _IMSI[:-_MSIN_LENGTH] + _write_in_base_3(number + 1, _MSIN_LENGTH)


def _make_imei(lab_imei: str, session: int) -> str:
    # The last digits of the serial number. `Masked-IMEISV` hides them, so
    # that one does not need a change.
    serial = (int(lab_imei[-_IMEI_DIGITS:]) + session) % 10**_IMEI_DIGITS
    return f"{lab_imei[:-_IMEI_DIGITS]}{serial:0{_IMEI_DIGITS}}"


def _list_common_rules(
    imsi: str, lab_imei: str, lab_guti: str, session: int
) -> list[Rule]:
    imei = _make_imei(lab_imei, session)
    return [
        (Form.TEXT, _IMSI, imsi),
        (Form.HUFFMAN, _IMSI, imsi),
        (Form.SWAPPED_DIGITS, _IMSI, imsi),
        (Form.TEXT, lab_imei, imei),
        (Form.SWAPPED_DIGITS, lab_imei, imei),
        (Form.BYTES, lab_guti, f"{int(lab_guti, 16) + session:x}"),
    ]


def _list_4g_subscriber_rules(session: int) -> list[Rule]:
    # Two Diameter nodes of the lab started in this second.
    start = 1798200402
    return [
        *_list_common_rules(
            _make_imsi(2 * session), "35349006987331", _4G_GUTI, session
        ),
        (Form.TEXT, f";{start};", f";{start + session};"),
    ]


def _list_5g_subscriber_rules(session: int) -> list[Rule]:
    imsi = _make_imsi(2 * session + 1)
    old, new = (value[-_MSIN_LENGTH:] for value in (_IMSI, imsi))
    # A SUCI with the null scheme: type and PLMN, routing indicator, scheme
    # and key of the home network, then the MSIN.
    identity = "10001f0100000000"
    text = "suci-0-001-01-0000-0-0-"
    return [
        *_list_common_rules(imsi, "43708161258161", _5G_GUTI, session),
        (Form.TEXT, text + old, text + new),
        (Form.HUFFMAN, text + old, text + new),
        (Form.SWAPPED_DIGITS, identity + old, identity + new),
    ]


def _list_network_rules(old: str, new: str) -> list[Rule]:
    old_bytes, new_bytes = (
        bytes(int(part) for part in network.split(".")).hex()
        for network in (old, new)
    )
    return [
        (Form.BYTES, old_bytes, new_bytes),
        (Form.TEXT, f"{old}.", f"{new}."),
        (Form.HUFFMAN, f"{old}.", f"{new}."),
    ]


def _list_4g_address_rules(site: int) -> list[Rule]:
    return [
        *_list_network_rules("10.40.0", f"10.{100 + site}.0"),
        *_list_network_rules("10.40.1", f"10.{100 + site}.1"),
        *_list_network_rules("10.45.0", f"10.{130 + site}.0"),
    ]


# SBI has addresses as text, so each new digit needs as many bits as the old
# one: 5 for the 0 of 10.50, and 6 for the others.
_5G_CORE_NUMBERS: Final = ["".join(pair) for pair in product("3456789", "012")]
_5G_UE_NUMBERS: Final = ["".join(pair) for pair in product("3456789", "345")]


def _list_5g_address_rules(site: int) -> list[Rule]:
    core = _5G_CORE_NUMBERS[site]
    return [
        *_list_network_rules("10.50.0", f"10.{core}.0"),
        *_list_network_rules("10.50.1", f"10.{core}.1"),
        *_list_network_rules("10.46.0", f"10.{_5G_UE_NUMBERS[site]}.0"),
    ]


SOURCES: Final = (
    Source(
        "4g",
        "lab/4g/3a/lab-4g-3a.pcapng",
        _list_4g_address_rules,
        _list_4g_subscriber_rules,
    ),
    Source(
        "5g",
        "lab/5g/3a/lab-5g-3a.pcapng",
        _list_5g_address_rules,
        _list_5g_subscriber_rules,
    ),
)
