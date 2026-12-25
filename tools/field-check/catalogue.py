"""Read what the design says about tshark from the tables of the SAD.

The SAD is the approved list of fields (SAD-PSIM-001, annex Z.1). A second
list in the code could differ from it, so there is none.
"""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Final

from wireshark_image import FieldCheckError

FIELD_HEADER: Final = ("Field", "Kiểu", "Tên trong Wireshark", "Dùng cho")
CODE_HEADER: Final = ("Giao thức", "Mã", "Tên trong Wireshark")
PREFERENCE_HEADER: Final = ("Preference", "Mặc định", "Giá trị PSIM", "Lý do")

# The first column of the code tables, and the field that carries the code.
CODE_FIELDS: Final = {
    "S1AP": "s1ap.procedureCode",
    "X2AP": "x2ap.procedureCode",
    "NGAP": "ngap.procedureCode",
    "XnAP": "xnap.procedureCode",
    "PFCP": "pfcp.msg_type",
    "GTP-U": "gtp.message",
    "GTPv2-C": "gtpv2.message_type",
    "GTPv2-C, N26 và S10": "gtpv2.message_type",
    "NAS-EPS, EMM": "nas-eps.nas_msg_emm_type",
    "NAS-EPS, ESM": "nas-eps.nas_msg_esm_type",
    "NAS-5GS, 5GMM": "nas-5gs.mm.message_type",
    "NAS-5GS, 5GSM": "nas-5gs.sm.message_type",
    "Diameter, application": "diameter.applicationId",
    "Diameter, command": "diameter.cmd.code",
}

_CODE_SPAN = re.compile(r"`([^`]+)`")


@dataclass(frozen=True, slots=True)
class Field:
    """A field of a dissector."""

    name: str
    type: str
    label: str


@dataclass(frozen=True, slots=True)
class Code:
    """A value of a field, with the name that Wireshark gives it."""

    field: str
    value: int
    label: str


@dataclass(frozen=True, slots=True)
class Preference:
    """A preference and its default value."""

    name: str
    default: str


def list_fields(text: str) -> list[Field]:
    """Return the fields in the tables of annex Z.1."""
    return [
        Field(_get_code_span(name), kind, label)
        for name, kind, label, _ in _iter_rows(text, FIELD_HEADER)
    ]


def list_codes(text: str) -> list[Code]:
    """Return the message codes in the tables of annex Z.1."""
    codes = []
    for protocol, value, label in _iter_rows(text, CODE_HEADER):
        if protocol not in CODE_FIELDS:
            raise FieldCheckError(f"no field is known for {protocol!r}")
        codes.append(Code(CODE_FIELDS[protocol], int(value), label))
    return codes


def list_preferences(text: str) -> list[Preference]:
    """Return the preferences of table C4-2 with their default values."""
    return [
        Preference(name, default)
        for names, default, _, _ in _iter_rows(text, PREFERENCE_HEADER)
        for name in _CODE_SPAN.findall(names)
    ]


def _iter_rows(text: str, header: tuple[str, ...]) -> Iterator[list[str]]:
    """Yield the rows of all tables with this header.

    Raises:
        FieldCheckError: There is no such table, or a row has another size.
    """
    in_table = False
    is_found = False
    for line in text.splitlines():
        if not line.startswith("|"):
            in_table = False
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if tuple(cells) == header:
            in_table = is_found = True
        elif in_table and not set(line) <= set("|-: "):
            if len(cells) != len(header):
                raise FieldCheckError(f"wrong number of cells in {line!r}")
            yield cells
    if not is_found:
        raise FieldCheckError(f"no table has the header {header}")


def _get_code_span(cell: str) -> str:
    match = _CODE_SPAN.fullmatch(cell)
    if match is None:
        raise FieldCheckError(f"no field name in {cell!r}")
    return match[1]
