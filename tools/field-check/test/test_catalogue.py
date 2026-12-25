from pathlib import Path

import pytest

from catalogue import (
    Code,
    Field,
    Preference,
    list_codes,
    list_fields,
    list_preferences,
)
from wireshark_image import FieldCheckError

SAD_DIR = Path(__file__).parents[3] / "docs/architecture/SAD-PSIM-001"

FIELD_TABLE = """\
| Field | Kiểu | Tên trong Wireshark | Dùng cho |
|---|---|---|---|
| `gtpv2.cause` | UINT8 | Cause | Cause |

| Other | Table |
|---|---|
| `a.b` | c |
"""


def test_given_field_table_when_read_then_other_tables_are_left_out() -> None:
    assert list_fields(FIELD_TABLE) == [Field("gtpv2.cause", "UINT8", "Cause")]


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("no table", id="no_table"),
        pytest.param(FIELD_TABLE.replace("| UINT8 ", ""), id="lost_cell"),
        pytest.param(FIELD_TABLE.replace("`", ""), id="no_code_span"),
    ],
)
def test_given_wrong_table_when_read_then_error(text: str) -> None:
    with pytest.raises(FieldCheckError):
        list_fields(text)


def test_given_unknown_protocol_when_read_then_error_shows_it() -> None:
    text = "| Giao thức | Mã | Tên trong Wireshark |\n| ABC | 1 | x |\n"

    with pytest.raises(FieldCheckError, match="ABC"):
        list_codes(text)


def test_given_two_names_in_a_row_when_read_then_two_preferences() -> None:
    text = (
        "| Preference | Mặc định | Giá trị PSIM | Lý do |\n"
        "| `s1ap.a`, `ngap.a` | TRUE | TRUE | x |\n"
    )

    assert list_preferences(text) == [
        Preference("s1ap.a", "TRUE"),
        Preference("ngap.a", "TRUE"),
    ]


def test_given_the_sad_when_read_then_whole_catalogue() -> None:
    fields_part = next(SAD_DIR.glob("Z01_*.md")).read_text(encoding="utf-8")
    preferences_part = next(SAD_DIR.glob("C04_*.md")).read_text(
        encoding="utf-8"
    )

    # The SAD says 322: it does not count the three names that start with "_ws".
    assert len({field.name for field in list_fields(fields_part)}) == 325
    assert Code("s1ap.procedureCode", 9, "id-InitialContextSetup") in (
        list_codes(fields_part)
    )
    assert len(list_preferences(preferences_part)) == 17
