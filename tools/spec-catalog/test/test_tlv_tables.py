import pytest

from psim_core.model.spec_entry import SpecEntry, SpecIE
from psim_core.model.spec_generation import DifferenceKind
from tlv_reference import Code, ReferenceIE, compare_message, load_reference
from tlv_tables import IETypes, TlvDocument, TlvMessage, find_table
from word_tables import Block, Cell, Heading, SpecTableError, Table

HEADER = ("Information elements", "P", "Condition / Comment", "IE Type", "Ins.")
TYPES = (
    ("IE Type value", "Information elements", "Comment / Reference"),
    ("2", "Cause", "Variable Length / 8.4"),
    ("87", "Fully Qualified TEID (F-TEID)", "Extendable / 8.22"),
    ("93", "Bearer Context", "Extendable / 8.28"),
    ("94", "First Action", "Extendable / Table 7.2.1-3"),
    ("95", "Second Action", "Extendable / Clause 7.2.1-4"),
    ("96 to 98", "Spare", ""),
)


def _table(*rows: tuple[str, ...]) -> Table:
    return Table(tuple(tuple(Cell((text,)) for text in row) for row in rows))


def _group(name: str, *rows: tuple[str, ...]) -> Table:
    return _table(("Octet 1", f"{name} (decimal)"), HEADER, *rows)


CAUSE = ("Cause", "M", "", "Cause", "0")
MESSAGE_TABLES: tuple[Block, ...] = (
    "Table 7.2.1-2: Bearer Context within Sample Request",
    _group("Bearer Context IE Type = 93", CAUSE),
    "Table 7.2.1-3: First Action IE",
    _group("First Action IE Type = 94", CAUSE),
    "Table 7.2.1-4: Second Action IE",
    _group(
        "Second Action IE Type = 95",
        ("Same IEs and requirements as defined in Table 7.2.1-3",),
    ),
)


def _read(
    *rows: tuple[str, ...], aliases: dict[str, str] | None = None
) -> TlvMessage:
    blocks: list[Block] = [
        Heading("7.2.1", "Sample Request", 3),
        "Table 7.2.1-1: Information Elements in a Sample Request",
        _table(HEADER, *rows),
        *MESSAGE_TABLES,
        Heading("8.1", "Types", 2),
        _table(*TYPES),
    ]
    types = IETypes(find_table(blocks, "8.1"), aliases or {})
    return TlvDocument(blocks, types).read_message("7.2.1", {})


def test_given_row_when_read_then_code_instance_and_clause() -> None:
    row = ("Sender F-TEID", "O", "", "F-TEID", "1")

    message = _read(CAUSE, row)

    assert message.title == "Sample Request"
    assert message.ies[1].model_dump(exclude_none=True) == {
        "id": "Sender-F-TEID",
        "name": "Sender F-TEID",
        "presence": "O",
        "type": "F-TEID",
        "ref": "8.22",
        "attrs": {"ie_type": 87, "instance": 1},
        "field_hints": (),
        "children": (),
    }


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        (("M",), "M"),
        (("O", "O"), "O"),
        (("C",), "C"),
        (("CO",), "C"),
        (("M", "O"), "C"),
    ],
)
def test_given_rows_for_conditions_when_read_then_one_presence(
    values: tuple[str, ...], expected: str
) -> None:
    first, *others = values
    rows = [("Cause", first, "", "Cause", "0")]
    rows += [("", value, "Condition", "", "") for value in others]

    (ie,) = _read(*rows).ies

    assert ie.presence == expected
    assert ie.condition == ("Table 7.2.1-1" if expected == "C" else None)


@pytest.mark.parametrize("name", ["Bearer Context", "First Action"])
def test_given_grouped_ie_when_read_then_children(name: str) -> None:
    (ie,) = _read((name, "M", "", name, "0")).ies

    assert [child.id for child in ie.children] == ["Cause"]


def test_given_table_that_names_other_when_read_then_same_children() -> None:
    name = "Second Action"

    (ie,) = _read((name, "M", "", name, "0")).ies

    assert [child.id for child in ie.children] == ["Cause"]


def test_given_alias_when_read_then_code_of_its_type() -> None:
    row = ("Reason", "M", "", "Reason", "0")

    (ie,) = _read(row, aliases={"Reason": "Cause"}).ies

    assert ie.attrs is not None
    assert ie.attrs.ie_type == 2


def test_given_unknown_type_when_read_then_error() -> None:
    with pytest.raises(SpecTableError, match="no code for 'Reason'"):
        _read(("Reason", "M", "", "Reason", "0"))


def test_given_alias_of_unknown_type_when_read_then_error() -> None:
    with pytest.raises(SpecTableError, match="alias 'Reason'"):
        _read(CAUSE, aliases={"Reason": "Absent"})


def _entry(ies: tuple[SpecIE, ...]) -> SpecEntry:
    return SpecEntry.from_document(
        {
            "schema_version": 1,
            "spec_key": "sample.Request",
            "protocol": "sample",
            "name": "Sample Request",
            "release": "Rel-19",
            "source": {
                "doc": "TS 99.001",
                "version": "19.1.0",
                "kind": "ie_table",
            },
            "ies": [ie.model_dump(exclude_none=True) for ie in ies],
            "generated": {
                "tool_rev": "test",
                "at": "2026-12-29T00:00:00Z",
                "reviewed": False,
            },
        }
    )


INNER: dict[Code, ReferenceIE] = {(2, 0): ReferenceIE(is_mandatory=True)}
GROUP = ReferenceIE(is_mandatory=True, children=INNER)


@pytest.mark.parametrize(
    ("reference", "expected"),
    [
        pytest.param({(93, 0): GROUP}, [], id="same"),
        pytest.param(
            {(93, 1): GROUP},
            [
                ("Bearer-Context", DifferenceKind.ADDED),
                ("type 93 instance 1", DifferenceKind.REMOVED),
            ],
            id="instance",
        ),
        pytest.param(
            {(93, 0): ReferenceIE(is_mandatory=False, children=INNER)},
            [("Bearer-Context", DifferenceKind.PRESENCE)],
            id="presence",
        ),
        pytest.param(
            {(93, 0): ReferenceIE(is_mandatory=True)},
            [("Bearer-Context", DifferenceKind.TYPE)],
            id="no-group",
        ),
        pytest.param(
            {
                (93, 0): ReferenceIE(
                    is_mandatory=True,
                    children=INNER | {(3, 0): ReferenceIE(is_mandatory=False)},
                )
            },
            [("Bearer-Context/type 3 instance 0", DifferenceKind.REMOVED)],
            id="inside-group",
        ),
    ],
)
def test_given_reference_when_compared_then_differences(
    reference: dict[Code, ReferenceIE],
    expected: list[tuple[str, DifferenceKind]],
) -> None:
    ies = _read(("Bearer Context", "M", "", "Bearer Context", "0")).ies

    found = compare_message(_entry(ies), reference)

    assert [(item.ie, item.kind) for item in found] == expected


def test_given_pycrate_classes_when_loaded_then_codes() -> None:
    with_instance = load_reference("TS29274_GTPC.CreateSessionReq")
    without = load_reference("TS29244_PFCP.PFCPSessionReportReq")

    assert (1, 0) in with_instance
    assert without[80, None].children
