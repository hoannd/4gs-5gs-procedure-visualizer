from ipaddress import IPv4Address, IPv6Address

import pytest

from psim_core.model.errors import InputDataError
from psim_core.publication.pseudonyms import PseudonymMapper
from psim_core.test.privacy_samples import PRIVACY_RULES

IMSI = "001010000000001"
MAPPER = PseudonymMapper(b"a" * 32, PRIVACY_RULES, ["00101"])
OTHER_TRACE = PseudonymMapper(b"b" * 32, PRIVACY_RULES, ["00101"])
IMEISV = "3534900698733210"


def test_given_one_trace_when_imsi_mapped_twice_then_same_alias() -> None:
    again = PseudonymMapper(b"a" * 32, PRIVACY_RULES, ["00101"])

    assert MAPPER.map_subscriber(IMSI) == again.map_subscriber(IMSI)


def test_given_two_traces_when_imsi_mapped_then_aliases_differ() -> None:
    assert MAPPER.map_subscriber(IMSI) != OTHER_TRACE.map_subscriber(IMSI)


def test_given_fixed_secret_when_mapped_then_values_never_change() -> None:
    # Published packs keep their values, so a change here breaks the link
    # between an old and a new pack of one trace.
    assert MAPPER.map_subscriber(IMSI) == "001019837067888"
    assert MAPPER.map_device(IMEISV) == "2690299835198400"
    assert MAPPER.map_temporary_id(1) == 0x8C0B7659
    assert MAPPER.map_cell(0x19B01, 28) == 0x7B613AD
    assert (
        str(MAPPER.map_ue_address(IPv4Address("10.45.0.2"))) == "249.21.24.236"
    )


def test_given_imsi_when_mapped_then_only_msin_changes() -> None:
    false = MAPPER.map_subscriber(IMSI)

    assert len(false) == len(IMSI)
    assert false.isdigit()
    assert false.startswith("00101")
    assert false != IMSI


@pytest.mark.parametrize(
    ("networks", "kept"),
    [
        (["310410"], "310410"),
        ([], "31041"),
        # Both can be true, so the digit that may be of the MSIN changes.
        (["310410", "31041"], "31041"),
    ],
)
def test_given_long_network_code_when_mapped_then_known_part_stays(
    networks: list[str], kept: str
) -> None:
    mapper = PseudonymMapper(b"a" * 32, PRIVACY_RULES, networks)
    numbers = [f"310410{index:09}" for index in range(40)]

    false = [mapper.map_subscriber(number) for number in numbers]

    assert all(value.startswith(kept) for value in false)
    if len(kept) == 5:
        assert len({value[5] for value in false}) > 1


def test_given_one_free_digit_when_mapped_then_never_the_real_one() -> None:
    numbers = [f"00101{digit}" for digit in range(10)]

    assert all(MAPPER.map_subscriber(item) != item for item in numbers)


@pytest.mark.parametrize(
    ("number", "kept"),
    [
        ("84912345678", "84"),
        ("12025550123", "1"),
        ("855123456789", "855"),
        ("0912345678", ""),
        ("84", ""),
    ],
)
def test_given_phone_number_when_mapped_then_country_code_stays(
    number: str, kept: str
) -> None:
    false = MAPPER.map_phone_number(number)

    assert len(false) == len(number)
    assert false.startswith(kept)
    assert false != number
    assert false[len(kept) :] != number[len(kept) :]


def test_given_forms_of_device_when_mapped_then_they_agree() -> None:
    short = MAPPER.map_device(IMEISV[:14])
    imei = MAPPER.map_device(IMEISV[:14] + "9")
    full = MAPPER.map_device(IMEISV)

    assert (len(short), len(imei), len(full)) == (14, 15, 16)
    assert imei[:14] == full[:14] == short != IMEISV[:14]


def test_given_imei_when_mapped_then_check_digit_is_correct() -> None:
    false = MAPPER.map_device("353490069873329")

    digits = [int(digit) for digit in false]
    doubled = [sum(divmod(2 * digit, 10)) for digit in digits[1::2]]
    assert (sum(digits[::2]) + sum(doubled)) % 10 == 0


def test_given_masked_device_when_known_then_it_follows_full_one() -> None:
    masked = f"{IMEISV[:10]}ffff{IMEISV[14:]}"

    false = MAPPER.map_masked_device(masked, [IMEISV, "4370816125816151"])

    full = MAPPER.map_device(IMEISV)
    assert false == f"{full[:10]}ffff{full[14:]}"


def test_given_masked_device_when_unknown_then_no_real_digits() -> None:
    masked = f"{IMEISV[:10]}ffff{IMEISV[14:]}"

    false = MAPPER.map_masked_device(masked, [])

    assert false[10:14] == "ffff"
    assert false[:10] != IMEISV[:10]


def test_given_device_without_mask_when_mapped_then_all_digits_change() -> None:
    assert MAPPER.map_masked_device(IMEISV, []) == MAPPER.map_device(IMEISV)


def test_given_long_scheme_output_when_mapped_then_same_length() -> None:
    output = bytes(range(46))

    false = MAPPER.map_concealed_subscriber(output)

    assert len(false) == len(output)
    assert false != output
    assert false != OTHER_TRACE.map_concealed_subscriber(output)


def test_given_cells_of_one_station_when_mapped_then_station_is_common() -> (
    None
):
    station = 0x19B
    cells = [MAPPER.map_cell(station << 8 | cell, 28) for cell in (1, 2)]

    assert [cell >> 8 for cell in cells] == [MAPPER.map_cell(station, 20)] * 2
    assert cells[0] != cells[1]


def test_given_all_short_cells_when_mapped_then_one_to_one() -> None:
    false = {MAPPER.map_cell(number, 10) for number in range(1 << 10)}

    assert false == set(range(1 << 10))


def test_given_temporary_id_when_mapped_then_32_bits() -> None:
    false = [MAPPER.map_temporary_id(number) for number in range(100)]

    assert len(set(false)) == 100
    assert all(0 <= number < 1 << 32 for number in false)


def test_given_addresses_when_mapped_then_each_range_is_used() -> None:
    old = IPv4Address("10.45.0.2")
    new = IPv6Address("2001:db9::1")
    addresses = PRIVACY_RULES.false_addresses

    assert MAPPER.map_ue_address(old) in addresses.ue.ipv4_network
    assert MAPPER.map_ue_address(new) in addresses.ue.ipv6_network
    assert MAPPER.map_node_address(old) in addresses.node.ipv4_network
    assert MAPPER.map_node_address(new) in addresses.node.ipv6_network


@pytest.mark.parametrize(
    "value", ["", "00101", "imsi-001010000000001", "٣" * 9]
)
def test_given_no_imsi_when_mapped_then_error_hides_value(value: str) -> None:
    with pytest.raises(InputDataError) as caught:
        MAPPER.map_subscriber(value)

    assert not value or value not in str(caught.value)


def test_given_wrong_number_when_mapped_then_refused() -> None:
    with pytest.raises(InputDataError):
        MAPPER.map_temporary_id(1 << 32)
    with pytest.raises(InputDataError):
        MAPPER.map_cell(4, 2)
    with pytest.raises(InputDataError):
        MAPPER.map_concealed_subscriber(b"")
    with pytest.raises(InputDataError):
        PseudonymMapper(b"short", PRIVACY_RULES, [])


def test_given_traces_when_time_shift_computed_then_fixed_and_years() -> None:
    year = 365 * 24 * 3600

    assert MAPPER.compute_time_shift() == 310571074
    assert OTHER_TRACE.compute_time_shift() != MAPPER.compute_time_shift()
    for secret in range(50):
        mapper = PseudonymMapper(bytes([secret]) * 32, PRIVACY_RULES, [])
        assert year <= mapper.compute_time_shift() < 10 * year
