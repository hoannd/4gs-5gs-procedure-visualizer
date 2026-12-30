import pytest

from catalogue import Code, Field, Preference
from check_fields import (
    ABSENT,
    PRESENT,
    check_code,
    check_fields,
    check_preference,
    check_presence,
    parse_fields,
    parse_preferences,
    parse_values,
    select_fields,
)
from wireshark_image import FieldCheckError

FIELDS_OUTPUT = (
    "P\tInternet Key Exchange\tike\n"
    "F\tInitiator SPI\tike.ispi\tFT_BYTES\tike\t\t0x0\t\n"
    "F\tFlags\tike.flags\tFT_UINT8\tike\tBASE_HEX\t0x0\t\n"
    "F\tFlags\ta11.flags\tFT_UINT8\ta11\tBASE_HEX\t0x0\t\n"
    "F\tCause\tgtpv2.cause\tFT_UINT8\tgtpv2\tBASE_DEC\t0x0\t\n"
    "F\tCause value\tgtpv2.cause\tFT_UINT16\tgtpv2\tBASE_DEC\t0x0\t\n"
)
VALUES_OUTPUT = (
    "V\tgtpv2.cause\t16\tRequest accepted\n"
    "V\tpfcp.cause\t0x10\tOther\n"
    "V\tq931.type\t'B'\tBasic\n"
    "R\tgtpv2.cause\t1\t9\tReserved\n"
    "T\tpfcp.s\tPresent\tNot present\n"
)
CAUSE = Field("gtpv2.cause", "UINT8", "Cause")
OLD_FLAGS = Field("isakmp.flags", "UINT8", "Flags")
OLD_SPI = Field("isakmp.ispi", "BYTES", "Initiator SPI")


def test_given_fields_output_when_parsed_then_all_definitions_stay() -> None:
    fields = parse_fields(FIELDS_OUTPUT)

    assert fields["ike"] == [Field("ike", "protocol", "Internet Key Exchange")]
    assert fields["gtpv2.cause"] == [
        CAUSE,
        Field("gtpv2.cause", "UINT16", "Cause value"),
    ]


def test_given_unknown_line_when_parsed_then_error_shows_it() -> None:
    with pytest.raises(FieldCheckError, match="usage"):
        parse_fields("usage: tshark\n")


def test_given_values_output_when_parsed_then_only_single_values() -> None:
    assert parse_values(VALUES_OUTPUT) == {
        ("gtpv2.cause", 16): {"Request accepted"},
        ("pfcp.cause", 16): {"Other"},
    }


def test_given_preferences_when_parsed_then_comments_are_left_out() -> None:
    output = (
        "# Whether to decipher\n"
        "# TRUE or FALSE (case-insensitive)\n"
        "#nas-eps.null_decipher: TRUE\n"
        "tls.keylog_file: \n"
    )

    preferences = parse_preferences(output)

    assert preferences["nas-eps.null_decipher"] == "TRUE"
    assert preferences["tls.keylog_file"] == ""


def test_given_one_equal_definition_when_checked_then_ok() -> None:
    (finding,) = check_fields([CAUSE], [CAUSE], parse_fields(FIELDS_OUTPUT))

    assert finding.is_ok


def test_given_other_type_when_checked_then_warning_shows_both() -> None:
    want = Field("ike.ispi", "UINT64", "Initiator SPI")

    (finding,) = check_fields([want], [want], parse_fields(FIELDS_OUTPUT))

    assert not finding.is_ok
    assert not finding.is_failure
    assert str(finding) == (
        "WARN  ike.ispi: want UINT64, Initiator SPI, got BYTES, Initiator SPI"
    )


def test_given_renamed_protocol_when_checked_then_new_names() -> None:
    lost = [OLD_FLAGS, OLD_SPI]

    findings = check_fields(lost, lost, parse_fields(FIELDS_OUTPUT))

    assert all(finding.is_failure for finding in findings)
    assert [finding.got for finding in findings] == [
        "absent, similar: ike.flags",
        "absent, similar: ike.ispi",
    ]


def test_given_wrong_name_when_checked_then_close_names() -> None:
    want = Field("gtpv2.causes", "UINT8", "Cause")

    (finding,) = check_fields([want], [], parse_fields(FIELDS_OUTPUT))

    assert finding.got == "absent, similar: gtpv2.cause"


@pytest.mark.parametrize(
    ("code", "want"),
    [
        pytest.param(
            Code("gtpv2.cause", 16, "Request accepted"),
            "Request accepted",
            id="equal",
        ),
        pytest.param(
            Code("gtpv2.cause", 16, "Accepted"), "Request accepted", id="name"
        ),
        pytest.param(Code("gtpv2.cause", 17, "Any"), ABSENT, id="no_value"),
    ],
)
def test_given_code_when_checked_then_name_of_wireshark(
    code: Code, want: str
) -> None:
    assert check_code(code, parse_values(VALUES_OUTPUT)).got == want


def test_given_lost_preference_when_checked_then_absent() -> None:
    assert check_preference(Preference("a.b", "TRUE"), {}).got == ABSENT


def test_given_names_when_selected_then_protocol_and_single_fields() -> None:
    selected = select_fields(
        ["gtpv2", "ike.ispi", "ike.none"],
        [CAUSE, OLD_SPI],
        parse_fields(FIELDS_OUTPUT),
    )

    assert selected == [
        CAUSE,
        Field("ike.ispi", "BYTES", "Initiator SPI"),
        Field("ike.none", "any type", "any label"),
    ]


def test_given_unknown_protocol_when_selected_then_error() -> None:
    with pytest.raises(FieldCheckError, match="nosuch"):
        select_fields(["nosuch"], [CAUSE], parse_fields(FIELDS_OUTPUT))


def test_given_privacy_catalogue_when_checked_then_lost_field_is_error() -> (
    None
):
    fields = parse_fields(FIELDS_OUTPUT)

    found, lost = check_presence(["gtpv2.cause", "gtpv2.cuase"], fields)

    assert found.got == PRESENT
    assert lost.got.startswith(f"{ABSENT}, similar: gtpv2.cause")
    assert not lost.is_only_warning
