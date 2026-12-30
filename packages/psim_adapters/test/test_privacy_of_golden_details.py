"""The filter with the real catalogue, on the details of the golden traces.

These files are results of S8 that a person read, so the test needs no
Wireshark. The real values are those of the test SIMs of the lab.
"""

import re
from collections.abc import Iterable, Iterator
from pathlib import Path

import pytest

from psim_adapters.input_files import read_input_file
from psim_core.model.message_detail import DetailNode, MessageDetail
from psim_core.model.privacy_rules import PRIVACY_RULES_FILE, PrivacyRules
from psim_core.model.vocabulary import PrivacyProfile
from psim_core.publication.message_filter import MessageFilter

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
    assert len(before) >= 2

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
