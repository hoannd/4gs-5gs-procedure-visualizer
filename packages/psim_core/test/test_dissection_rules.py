import pytest

from psim_core.model.dissection_rules import DissectionRules
from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import (
    compute_files_rev,
    compute_files_sha256,
)
from psim_core.test.dissection_samples import RULES


def test_given_protocol_twice_when_read_then_refused() -> None:
    protocol = {"name": "link", "message_fields": ["link.type"]}

    with pytest.raises(InputDataError, match="unique_protocol"):
        DissectionRules.from_document(
            {"schema_version": 1, "protocols": [protocol, protocol]}
        )


def test_given_ciphered_rule_when_listed_then_header_field_too() -> None:
    inner = RULES.find_protocol("inner")

    assert inner is not None
    assert inner.list_fields() == (
        "inner.main",
        "inner.session",
        "inner.header",
        "inner.strange",
    )
    link = RULES.find_protocol("link")
    assert link is not None
    assert link.list_fields() == ("link.type", "link.id")
    assert RULES.find_protocol("ip") is None


def test_given_unknown_rule_without_content_when_read_then_refused() -> None:
    protocol = {"name": "a", "message_fields": ["a.type"], "unknown": {}}

    with pytest.raises(InputDataError, match="unknown_elements"):
        DissectionRules.from_document(
            {"schema_version": 1, "protocols": [protocol]}
        )


def test_given_files_when_hashed_then_rev_is_start_of_hash() -> None:
    files = {"b": b"2", "a": b"1"}

    whole = compute_files_sha256(files)

    assert whole.removeprefix("sha256:").startswith(compute_files_rev(files))
    assert whole == compute_files_sha256(dict(sorted(files.items())))
    assert whole != compute_files_sha256({**files, "b": b"3"})
