import copy
from collections.abc import Callable
from typing import Any

import pytest

from psim_core.model.errors import InputDataError
from psim_core.model.privacy_rules import PrivacyRules, ValueKind
from psim_core.test.privacy_samples import PRIVACY_DOCUMENT, PRIVACY_RULES


def test_given_catalogue_when_listed_then_each_field_is_there() -> None:
    assert PRIVACY_RULES.list_fields() == (
        "proto.mcc",
        "proto.mnc",
        "proto.imsi",
        "proto.key",
        "proto.data",
        "proto.type",
    )
    assert PRIVACY_RULES.identifiers.list_names() == ("imsi", "owner", "teid")


@pytest.mark.parametrize(
    ("path", "kind"),
    [
        ("/address", ValueKind.UE_ADDRESS),
        ("/list/0/ends/12/address", ValueKind.NODE_ADDRESS),
        ("/address/other", None),
        ("", None),
    ],
)
def test_given_member_when_searched_then_longest_rule_counts(
    path: str, kind: ValueKind | None
) -> None:
    assert PRIVACY_RULES.find_member_kind(path) is kind


def _repeat_field(document: Any) -> None:
    document["fields"]["key"].append("proto.imsi")


def _repeat_identifier(document: Any) -> None:
    document["identifiers"]["kept"].append("imsi")


def _share_addresses(document: Any) -> None:
    document["false_addresses"]["node"]["ipv4"] = "249.0.0.0/8"


def _break_range(document: Any) -> None:
    document["false_addresses"]["ue"]["ipv4"] = "10.0.0.1/8"


def _swap_versions(document: Any) -> None:
    document["false_addresses"]["ue"]["ipv4"] = "3ffe::/16"


@pytest.mark.parametrize(
    ("change", "error"),
    [
        (_repeat_field, "repeated_name"),
        (_repeat_identifier, "repeated_name"),
        (_share_addresses, "address_range"),
        (_break_range, "address_range"),
        (_swap_versions, "address_range"),
    ],
)
def test_given_fault_in_catalogue_when_read_then_refused(
    change: Callable[[Any], None], error: str
) -> None:
    document = copy.deepcopy(PRIVACY_DOCUMENT)
    change(document)

    with pytest.raises(InputDataError, match=error):
        PrivacyRules.from_document(document)
