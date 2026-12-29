from datetime import date

import pytest

from nas_reference import ReferenceIE, compare_message, load_reference
from nas_tables import NasMessage, read_nas_messages
from psim_core.model.errors import NotFoundError
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_generation import DifferenceKind
from word_tables import Block, Cell, Heading, SpecTableError, Table

HEADER = (
    "IEI",
    "Information Element",
    "Type/Reference",
    "Presence",
    "Format",
    "Length",
)
TYPE_ROW = ("", "Sample message identity", "Message type 9.7", "M", "V", "1")
RESULT_ROW = ("", "Result", "Result 9.9.3.4a", "M", "LV", "2-9")
TIMER_ROW = ("5F", "T1 value", "GPRS timer 9.9.3.1", "O", "TLV", "3")


def _table(*rows: tuple[str, ...]) -> Table:
    return Table(
        tuple(tuple(Cell((text,)) for text in row) for row in (HEADER, *rows))
    )


def _read(*rows: tuple[str, ...], after: tuple[Block, ...] = ()) -> NasMessage:
    blocks: list[Block] = [
        Heading("8.2.1", "Sample accept", 3),
        Heading("8.2.1.1", "Message definition", 4),
        "Direction:\tnetwork to UE",
        _table(TYPE_ROW, *rows),
        *after,
        Heading("8.2.2", "Other", 3),
        _table(TYPE_ROW),
    ]
    return read_nas_messages(blocks, ["8.2.1"])["8.2.1"]


def test_given_table_when_read_then_ies_have_codes_and_clauses() -> None:
    message = _read(RESULT_ROW, TIMER_ROW)

    assert (message.title, message.direction) == (
        "Sample accept",
        "network to UE",
    )
    _, result, timer = message.ies
    assert (result.id, result.presence, result.ref) == (
        "Result",
        "M",
        "9.9.3.4a",
    )
    assert timer.model_dump(exclude_none=True) == {
        "id": "T1-value",
        "name": "T1 value",
        "presence": "O",
        "type": "GPRS timer",
        "ref": "9.9.3.1",
        "attrs": {"iei": "5F", "format": "TLV", "length": "3"},
        "field_hints": (),
        "children": (),
    }


def test_given_conditional_ie_when_read_then_clause_of_condition() -> None:
    row = ("50", "GUTI", "Identity 9.9.3.12", "C", "TLV", "13")

    message = _read(row, after=(Heading("8.2.1.2", "GUTI", 4),))

    assert message.ies[-1].condition == "clause 8.2.1.2"


def test_given_same_name_two_times_when_read_then_two_ids() -> None:
    row = ("", "Spare half octet", "Spare half octet 9.5", "M", "V", "1/2")

    message = _read(row, row)

    assert [ie.id for ie in message.ies[1:]] == [
        "Spare-half-octet",
        "Spare-half-octet-2",
    ]


def test_given_second_table_when_read_then_parts_of_its_ie() -> None:
    row = ("71", "Container", "Container 9.9.3.9", "O", "TLV-E", "4-n")
    # The number of this heading is wrong, as one in TS 24.501 is. Its level
    # says that it belongs to the message.
    after = (
        Heading("8.2.1.2", "Container", 4),
        Heading("8.2.1.2.1", "Contents", 5),
        _table(TIMER_ROW),
        Heading("8.6.27.1", "Other IE", 4),
    )

    message = _read(row, after=after)

    assert [ie.id for ie in message.ies[-1].children] == ["T1-value"]


@pytest.mark.parametrize(
    "row",
    [
        pytest.param(("5F", *RESULT_ROW[1:]), id="mandatory-with-iei"),
        pytest.param(("", *TIMER_ROW[1:]), id="optional-without-iei"),
        pytest.param((*TIMER_ROW[:3], "X", "TLV", "3"), id="presence"),
        pytest.param(("5F", "T1", "GPRS timer", "O", "TLV", "3"), id="clause"),
        pytest.param(("5F", "T1", "Timer 9.9", "C", "TLV", "3"), id="reason"),
        pytest.param(TIMER_ROW[:5], id="cells"),
    ],
)
def test_given_row_of_new_form_when_read_then_error(
    row: tuple[str, ...],
) -> None:
    with pytest.raises(SpecTableError, match=r"clause 8\.2\.1"):
        _read(row)


def test_given_clause_without_table_when_read_then_error() -> None:
    with pytest.raises(SpecTableError, match=r"8\.2\.9"):
        read_nas_messages([], ["8.2.9"])


def _entry(*rows: tuple[str, ...]) -> SpecEntry:
    message = _read(*rows)
    ies = [ie.model_dump(exclude_none=True) for ie in message.ies]
    return SpecEntry.from_document(
        {
            "schema_version": 1,
            "spec_key": "sample.Accept",
            "protocol": "sample",
            "name": message.title,
            "release": "Rel-19",
            "source": {
                "doc": "TS 99.001",
                "version": "19.1.0",
                "kind": "ie_table",
            },
            "ies": ies,
            "generated": {
                "tool_rev": "test",
                "at": f"{date(2026, 12, 29)}T00:00:00Z",
                "reviewed": False,
            },
        }
    )


RESULT = ReferenceIE(None, "LV", None)
TIMER = ReferenceIE("5F", "TLV", None)


@pytest.mark.parametrize(
    ("reference", "expected"),
    [
        pytest.param((RESULT, TIMER), [], id="same"),
        pytest.param(
            (RESULT,), [("T1-value", DifferenceKind.ADDED)], id="only-table"
        ),
        pytest.param(
            (RESULT, TIMER, ReferenceIE("5C", "TLV", None)),
            [("IEI 5C", DifferenceKind.REMOVED)],
            id="only-pycrate",
        ),
        pytest.param(
            (RESULT, ReferenceIE("5F", "TV", "2")),
            [("T1-value", DifferenceKind.CODE)],
            id="format",
        ),
        pytest.param(
            (ReferenceIE(None, "V", "1"), TIMER),
            [("", DifferenceKind.TYPE)],
            id="mandatory",
        ),
    ],
)
def test_given_reference_when_compared_then_differences(
    reference: tuple[ReferenceIE, ...],
    expected: list[tuple[str, DifferenceKind]],
) -> None:
    entry = _entry(RESULT_ROW, TIMER_ROW)

    found = compare_message(entry, reference)

    assert [(item.ie, item.kind) for item in found] == expected


def test_given_pycrate_class_when_loaded_then_formats() -> None:
    ies = load_reference("TS24301_EMM.EMMServiceReject")

    assert ies[0] == ReferenceIE(None, "V", "1")
    assert all(ie.iei for ie in ies[1:])


def test_given_unknown_class_when_loaded_then_error() -> None:
    with pytest.raises(NotFoundError, match="Absent"):
        load_reference("TS24301_EMM.Absent")
