import pytest

from avp_entries import AVPBuilder, compare_avps
from avp_reference import ReferenceAVP, load_reference
from avp_tables import AVPDefinitions
from psim_core.model.spec_entry import SpecIE
from psim_core.model.spec_generation import DifferenceKind
from word_tables import Block, Cell, Heading, SpecTableError, Table

AVP_TABLE = Table(
    tuple(
        tuple(Cell((text,)) for text in row)
        for row in (
            ("Attribute Name", "AVP Code", "Clause defined", "Value Type"),
            ("Flags", "1405", "7.3.7", "Unsigned32"),
            ("Vector", "1414", "7.3.18", "Groupd"),
            ("NOTE: some text", "", "", ""),
        )
    )
)
GROUP = "Vector ::= <AVP header: 1414 10415>"
REFERENCE = {
    "session-id": ReferenceAVP(263, None, "UTF8String"),
    "flags": ReferenceAVP(1405, 10415, "Unsigned32"),
}


def _read(*lines: str) -> AVPDefinitions:
    blocks: list[Block] = [
        Heading("7.2.3", "Sample-Request (SAR) Command", 3),
        "Message Format",
        "< Sample-Request > ::= < Diameter Header: 316, REQ, PXY >",
        *lines,
        Heading("7.3.18", "Vector", 3),
        GROUP,
        "[ Flags ]",
        "*[ Vector ]",
        AVP_TABLE,
    ]
    return AVPDefinitions.read(blocks)


def _build(*lines: str) -> tuple[SpecIE, ...]:
    document = _read(*lines)
    builder = AVPBuilder([document], 10415, {"Groupd": "Grouped"}, REFERENCE)
    return builder.build_ies(document.get_command("7.2.3"), 2)


def test_given_command_when_read_then_avps_in_order() -> None:
    command = _read(
        "< Session-Id >",
        "{ Flags } ; Number of things",
        "1 * { Vector }* [ AVP ]",
        "NOTE: a text with [ Flags ]",
    ).get_command("7.2.3")

    assert command.code == 316
    assert [
        (part.name, part.is_mandatory, part.repeat) for part in command.parts
    ] == [
        ("Session-Id", True, None),
        ("Flags", True, None),
        ("Vector", True, "1*"),
    ]


def test_given_space_in_name_when_read_then_name_without_it() -> None:
    command = _read("[ Any- Flags ]").get_command("7.2.3")

    assert [part.name for part in command.parts] == ["Any-Flags"]


def test_given_avp_of_new_form_when_read_then_error() -> None:
    with pytest.raises(SpecTableError, match="Sample-Request"):
        _read("[ Flags or Vector ]")


def test_given_clause_without_command_when_read_then_error() -> None:
    with pytest.raises(SpecTableError, match=r"7\.9"):
        _read("[ Flags ]").get_command("7.9")


def test_given_avps_when_built_then_codes_and_presence() -> None:
    session, flags, other = _build("< Session-Id >", "[ Flags ]", "[ Other ]")

    assert session.model_dump(exclude_none=True)["attrs"] == {"avp_code": 263}
    assert (session.presence, session.ref) == ("M", None)
    assert flags.model_dump(exclude_none=True)["attrs"] == {
        "avp_code": 1405,
        "vendor_id": 10415,
    }
    assert (flags.presence, flags.ref, flags.type) == (
        "O",
        "7.3.7",
        "Unsigned32",
    )
    assert other.attrs is None


def test_given_group_inside_itself_when_built_then_depth_ends() -> None:
    (vector,) = _build("[ Vector ]")

    assert vector.type == "Grouped"
    second = vector.children[1]
    assert [ie.id for ie in second.children] == ["Flags", "Vector"]
    assert second.children[1].children == ()


@pytest.mark.parametrize(
    ("reference", "kind"),
    [
        ({}, DifferenceKind.ADDED),
        ({"flags": ReferenceAVP(6, None, None)}, DifferenceKind.CODE),
        ({"flags": ReferenceAVP(1405, 1, "Time")}, DifferenceKind.TYPE),
    ],
)
def test_given_other_dictionary_when_compared_then_difference(
    reference: dict[str, ReferenceAVP], kind: DifferenceKind
) -> None:
    (item,) = compare_avps("sample.Request", _build("[ Flags ]"), reference)

    assert (item.ie, item.kind) == ("Flags", kind)


def test_given_pycrate_when_loaded_then_base_avp_comes_first() -> None:
    reference = load_reference()

    assert reference["service-selection"].code == 493
    assert reference["termination-cause"] == ReferenceAVP(
        295, None, "Enumerated"
    )
    assert reference["ulr-flags"].vendor_id == 10415
