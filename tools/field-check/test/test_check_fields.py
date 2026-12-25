import pytest

from catalogue import Code, Field, Preference
from check_fields import (
    ABSENT,
    check_code,
    check_field,
    check_names,
    check_preference,
    list_similar_names,
    parse_fields,
    parse_preferences,
    parse_values,
)
from wireshark_image import FieldCheckError

FIELDS_OUTPUT = (
    "P\tInternet Key Exchange\tike\n"
    "F\tInitiator SPI\tike.ispi\tFT_BYTES\tike\t\t0x0\t\n"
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
    assert check_field(CAUSE, parse_fields(FIELDS_OUTPUT)).is_ok


def test_given_other_type_when_checked_then_warning_shows_both() -> None:
    want = Field("ike.ispi", "UINT64", "Initiator SPI")

    finding = check_field(want, parse_fields(FIELDS_OUTPUT))

    assert not finding.is_ok
    assert not finding.is_failure
    assert str(finding) == (
        "WARN  ike.ispi: want UINT64, Initiator SPI, got BYTES, Initiator SPI"
    )


def test_given_changed_prefix_when_checked_then_new_name_is_similar() -> None:
    fields = parse_fields(FIELDS_OUTPUT)

    assert list_similar_names(OLD_SPI, fields)[0] == "ike.ispi"
    finding = check_field(OLD_SPI, fields)
    assert finding.is_failure
    assert "similar: ike.ispi" in finding.got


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


def test_given_names_when_checked_then_protocol_and_single_fields() -> None:
    findings = check_names(
        ["gtpv2", "ike.ispi", "ike.none"],
        [CAUSE, OLD_SPI],
        parse_fields(FIELDS_OUTPUT),
    )

    assert [(f.subject, f.is_ok) for f in findings] == [
        ("gtpv2.cause", True),
        ("ike.ispi", True),
        ("ike.none", False),
    ]


def test_given_unknown_protocol_when_checked_then_error() -> None:
    with pytest.raises(FieldCheckError, match="nosuch"):
        check_names(["nosuch"], [CAUSE], parse_fields(FIELDS_OUTPUT))
