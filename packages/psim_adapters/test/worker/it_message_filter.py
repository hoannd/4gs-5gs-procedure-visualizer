"""Filter real messages, right after the pinned Wireshark decoded them.

The tree and the bytes must show one false value, in each code that an IMSI
has on the interfaces (IMP-PSIM-001, R1-13b).
"""

from collections.abc import Iterable, Iterator
from pathlib import Path

import pytest

from psim_adapters.input_files import read_input_file
from psim_adapters.test.worker.golden_traces import ROOT
from psim_adapters.wireshark.profile import WiresharkProfile
from psim_adapters.wireshark.sharkd_frame_reader import SharkdFrameReader
from psim_core.decoding.message_tree import build_message_trees
from psim_core.model.dissection_rules import (
    DISSECTION_RULES_FILE,
    DissectionRules,
)
from psim_core.model.message_detail import (
    DetailNode,
    FrameInfo,
    MessageDetail,
    MessageSummary,
)
from psim_core.model.privacy_rules import PRIVACY_RULES_FILE, PrivacyRules
from psim_core.model.vocabulary import CipherState, PrivacyProfile
from psim_core.publication.message_filter import MessageFilter
from psim_core.publication.pseudonyms import PseudonymMapper

pytestmark = pytest.mark.integration

CONTENT = ROOT / "content"
PRIVACY = read_input_file(CONTENT / PRIVACY_RULES_FILE, PrivacyRules)
DISSECTION = read_input_file(CONTENT / DISSECTION_RULES_FILE, DissectionRules)
PROFILE = WiresharkProfile.load(CONTENT)
FILES = PROFILE.build_files(PROFILE.describe())
SECRET = b"a" * 32
# The test SIM of the lab.
IMSI = "001010000000001"
FALSE_IMSI = PseudonymMapper(SECRET, PRIVACY, ["00101"]).map_subscriber(IMSI)


def _read_details(trace: Path, frame: int) -> list[MessageDetail]:
    return [
        MessageDetail(
            schema_version=1,
            key=f"{tree.frame}.{tree.sub}",
            frame=FrameInfo(number=frame, ts=0, len=0, cap_len=0),
            summary=MessageSummary(
                protocol=tree.protocol, msg_type="any", msg_name="any"
            ),
            cipher_state=CipherState.PLAIN,
            decode_quality=tree.decode_quality,
            sources=tree.sources,
            pdu=tree.pdu,
            carrier=tree.carrier,
            tree=tree.tree,
        )
        for item in SharkdFrameReader(FILES).read(trace, [frame])
        for tree in build_message_trees(item, DISSECTION)
    ]


def _iterate(nodes: Iterable[DetailNode]) -> Iterator[DetailNode]:
    for node in nodes:
        yield node
        yield from _iterate(node.children or ())


def _swap(data: bytes) -> str:
    text = data.hex()
    return "".join(text[i + 1] + text[i] for i in range(0, len(text), 2))


@pytest.mark.parametrize(
    ("trace", "frame", "field", "is_text"),
    [
        # NAS in S1AP: one half byte for each digit.
        ("4g/1a", 157, "e212.imsi", False),
        # Diameter on S6a: the digits as text.
        ("4g/1a", 158, "diameter.User-Name", True),
        # The JSON body of the SBI.
        ("5g/1b", 762, "json.3gpp.supi", True),
    ],
)
def test_given_imsi_on_interface_when_filtered_then_tree_and_bytes_agree(
    trace: str, frame: int, field: str, *, is_text: bool
) -> None:
    name = f"lab-{trace.replace('/', '-')}.pcapng"
    details = _read_details(ROOT / "test/golden/lab" / trace / name, frame)
    message_filter = MessageFilter(SECRET, PRIVACY, details)

    results = [
        message_filter.apply(detail, PrivacyProfile.PSEUDONYMIZED)
        for detail in details
    ]

    nodes = [
        (result, node)
        for result in results
        for node in _iterate(result.tree)
        if node.field == field
    ]
    assert nodes
    for result, node in nodes:
        assert node.masked
        assert FALSE_IMSI in node.label
        assert node.source is not None
        assert node.offset is not None
        assert node.length is not None
        block = result.sources[node.source].data
        data = block[node.offset : node.offset + node.length]
        shown = data.decode("latin-1") if is_text else _swap(data)
        assert FALSE_IMSI in shown
        assert result.privacy is not None
        assert any(
            item.source == node.source
            and node.offset <= item.offset < node.offset + node.length
            for item in result.privacy.masked
        )
    for result in results:
        for block in (source.data for source in result.sources):
            assert IMSI.encode() not in block
            assert IMSI not in _swap(block)
        for node in _iterate(result.carrier + result.tree):
            assert IMSI not in node.label
