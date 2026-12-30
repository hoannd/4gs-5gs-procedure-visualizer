"""The real catalogue of `content/`, with the real protocol adapters."""

from pathlib import Path

from psim_adapters.input_files import (
    read_adapter_files,
    read_decoding_rules,
    read_input_file,
)
from psim_core.model.privacy_rules import (
    PRIVACY_RULES_FILE,
    PrivacyRules,
    ValueKind,
)

CONTENT = Path(__file__).resolve().parents[3] / "content"
RULES = read_input_file(CONTENT / PRIVACY_RULES_FILE, PrivacyRules)
ADAPTERS = read_decoding_rules(CONTENT).adapters


def test_given_adapters_when_compared_then_catalogue_has_each_identifier() -> (
    None
):
    used = {
        name for adapter in ADAPTERS for name in adapter.list_identifier_names()
    }

    assert set(RULES.identifiers.list_names()) == used


def test_given_masked_identifier_when_read_then_its_field_is_known() -> None:
    # The value of an identifier must not stay in the field it comes from.
    fields = {*RULES.list_fields()}
    masked = {
        *RULES.identifiers.by_role,
        *(
            name
            for names in RULES.identifiers.masked.values()
            for name in names
        ),
    }

    assert [
        source.field
        for adapter in ADAPTERS
        for name in masked
        for source in adapter.list_sources(name)
        if source.field not in fields
    ] == []


def test_given_body_of_nrf_when_searched_then_address_is_one_of_a_node() -> (
    None
):
    service = "/nfProfile/nfServiceList/5/ipEndPoints/0/ipv4Address"

    assert RULES.find_member_kind(service) is ValueKind.NODE_ADDRESS
    assert RULES.find_member_kind("/ipv4Address") is ValueKind.UE_ADDRESS
    assert RULES.find_member_kind("/encOpcKey") is ValueKind.KEY


def test_given_catalogue_when_adapter_rev_made_then_not_a_part_of_it() -> None:
    assert Path(PRIVACY_RULES_FILE).name not in read_adapter_files(CONTENT)
