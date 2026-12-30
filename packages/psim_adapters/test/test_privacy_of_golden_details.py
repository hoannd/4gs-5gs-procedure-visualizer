"""The filter with the real catalogue, on the details of the golden traces.

These files are results of S8 that a person read, so the test needs no
Wireshark. The real values are those of the test SIMs of the lab.
"""

import json
import re
from collections.abc import Iterable, Iterator
from pathlib import Path

import pytest

from psim_adapters.input_files import read_input_file
from psim_core.model.catalog import UEIdentifier
from psim_core.model.errors import InputDataError
from psim_core.model.message_detail import DetailNode, MessageDetail
from psim_core.model.privacy_rules import PRIVACY_RULES_FILE, PrivacyRules
from psim_core.model.vocabulary import PrivacyProfile
from psim_core.publication.message_filter import MessageFilter
from psim_core.publication.privacy_filter import (
    TraceIdentifiers,
    filter_details,
)

ROOT = Path(__file__).resolve().parents[3]
RULES = read_input_file(ROOT / "content" / PRIVACY_RULES_FILE, PrivacyRules)
SECRET = b"a" * 32
# The IMSIs of the lab differ only in the last digits.
REAL_DIGITS = ("00101000000", "353490069873", "437081612581")
REAL_ADDRESSES = ("10.45.0.", "10.46.0.", "10.40.0.", "10.50.0.")
# The name of a machine. The realm is the name of the network, and it stays.
REAL_HOST = re.compile(rb"[a-z]+\.localdomain")


def _iterate(nodes: Iterable[DetailNode]) -> Iterator[DetailNode]:
    for node in nodes:
        yield node
        yield from _iterate(node.children or ())


def _find_real_values(detail: MessageDetail) -> list[str]:
    blocks = [source.data for source in detail.sources]
    blocks += [
        node.label.encode() for node in _iterate(detail.carrier + detail.tree)
    ]
    found = []
    for data in blocks:
        plain = data.hex()
        swapped = "".join(
            plain[i + 1] + plain[i] for i in range(0, len(plain), 2)
        )
        found += [
            digits
            for digits in REAL_DIGITS
            if digits in plain or digits in swapped or digits.encode() in data
        ]
        found += [
            address
            for address in REAL_ADDRESSES
            if address.encode() in data
            or bytes(map(int, address.split(".")[:3])) in data
        ]
        found += [match.decode() for match in REAL_HOST.findall(data)]
    return found


@pytest.mark.parametrize(
    "trace",
    [
        "lab/4g/1a",
        "lab/4g/6a",
        "lab/5g/1a",
        "lab/5g/1b",
        "long/4g/three-ues",
        "long/5g/three-ues",
    ],
)
def test_given_golden_details_when_filtered_then_no_real_value_stays(
    trace: str,
) -> None:
    directory = ROOT / "test/golden" / trace / "expected/message-detail"
    details = [
        MessageDetail.from_json(path.read_bytes())
        for path in sorted(directory.glob("*.json"))
    ]
    before = {value for item in details for value in _find_real_values(item)}
    assert before

    message_filter = MessageFilter(SECRET, RULES, details)
    results = [
        message_filter.apply(item, PrivacyProfile.PSEUDONYMIZED)
        for item in details
    ]

    assert {
        (item.key, value)
        for item in results
        for value in _find_real_values(item)
    } == set()
    # Only values change: the web draws the same tree and the same bytes.
    for old, new in zip(details, results, strict=True):
        assert [node.field for node in _iterate(new.tree)] == [
            node.field for node in _iterate(old.tree)
        ]
        assert [len(source.data) for source in new.sources] == [
            source.length for source in old.sources
        ]


def _filter_trace(
    directory: Path, rules: PrivacyRules
) -> tuple[dict[str, MessageDetail], dict[str, MessageDetail]]:
    """Run both layers on a trace.

    Returns:
        The messages before the filter, and after it.
    """
    details = {
        item.key: item
        for path in sorted((directory / "message-detail").glob("*.json"))
        for item in [MessageDetail.from_json(path.read_bytes())]
    }
    # What S5 knows is what S4 read, so all UEs of the trace are one here.
    index = (directory / "message-index.jsonl").read_text(encoding="utf-8")
    identifiers = tuple(
        UEIdentifier(
            kind=item["kind"],
            value=item["value"],
            valid_from=0,
            valid_to=0,
            evidence_key=record["key"],
        )
        for record in map(json.loads, index.splitlines())
        for item in record["ids"]
    )
    result = filter_details(
        details,
        PrivacyProfile.PSEUDONYMIZED,
        secret=SECRET,
        rules=rules,
        identifiers=TraceIdentifiers(identifiers),
    )
    return details, dict(result.details)


def _remove_field(name: str) -> PrivacyRules:
    fields = {
        kind: rest
        for kind, names in RULES.fields.items()
        if (rest := tuple(item for item in names if item != name))
    }
    assert fields != RULES.fields
    return RULES.model_copy(update={"fields": fields})


@pytest.mark.parametrize(
    "directory",
    sorted((ROOT / "test/golden").glob("*/*/*/expected")),
    ids=lambda path: "/".join(path.parts[-4:-1]),
)
def test_given_all_golden_details_when_scanned_then_nothing_left(
    directory: Path,
) -> None:
    before, after = _filter_trace(directory, RULES)

    # One shift for the trace, so each interval stays to the nanosecond.
    shifts = {
        item.frame.ts - after[key].frame.ts for key, item in before.items()
    }
    assert len(shifts) == 1
    assert shifts.pop() >= 365 * 24 * 3600 * 10**9


@pytest.mark.parametrize(
    ("trace", "field"),
    [
        ("lab/4g/1a", "gtpv2.mei"),
        ("lab/4g/1a", "s1ap.Masked_IMEISV"),
        ("lab/4g/1a", "nas-eps.emm.m_tmsi"),
        ("lab/4g/1a", "nas-eps.esm.pdn_ipv4"),
        ("lab/4g/1a", "gtpv2.f_teid_ipv4"),
        ("lab/4g/1a", "diameter.Origin-Host"),
        ("lab/4g/1a", "s1ap.CellIdentity"),
        ("lab/5g/1a", "e212.assoc.imsi"),
        ("lab/5g/1a", "nas-5gs.5g_tmsi"),
        ("lab/5g/1a", "ngap.timeStamp"),
    ],
)
def test_given_field_missing_in_catalogue_when_filtered_then_stops(
    trace: str, field: str
) -> None:
    directory = ROOT / "test/golden" / trace / "expected"

    with pytest.raises(InputDataError, match="the pack still has real values"):
        _filter_trace(directory, _remove_field(field))
