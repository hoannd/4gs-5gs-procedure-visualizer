"""Filter real messages, right after the pinned Wireshark decoded them.

The tree and the bytes must show one false value, in each code that an IMSI
has on the interfaces (IMP-PSIM-001, R1-13b). With a gap in the catalogue
there is no result, so no pack (R1-13c).
"""

from collections.abc import Iterable, Iterator
from pathlib import Path

import pytest

from psim_adapters.input_files import read_input_file
from psim_adapters.test.worker.golden_traces import ROOT
from psim_adapters.wireshark.pcapng_reader import read_frames
from psim_adapters.wireshark.profile import WiresharkProfile
from psim_adapters.wireshark.sharkd_frame_reader import SharkdFrameReader
from psim_core.decoding.message_tree import build_message_trees
from psim_core.model.catalog import UEIdentifier
from psim_core.model.dissection_rules import (
    DISSECTION_RULES_FILE,
    DissectionRules,
)
from psim_core.model.errors import InputDataError
from psim_core.model.message_detail import (
    DetailNode,
    FrameInfo,
    MessageDetail,
    MessageSummary,
)
from psim_core.model.privacy_rules import PRIVACY_RULES_FILE, PrivacyRules
from psim_core.model.vocabulary import CipherState, PrivacyProfile
from psim_core.publication.message_filter import MessageFilter
from psim_core.publication.privacy_filter import (
    TraceIdentifiers,
    filter_details,
)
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
IMEISV = "3534900698733153"
FALSE_IMSI = PseudonymMapper(SECRET, PRIVACY, ["00101"]).map_subscriber(IMSI)


def _read_details(trace: Path, frame: int, ts: int = 0) -> list[MessageDetail]:
    return [
        MessageDetail(
            schema_version=1,
            key=f"{tree.frame}.{tree.sub}",
            frame=FrameInfo(number=frame, ts=ts, len=0, cap_len=0),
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


def _filter_both_layers(
    details: Iterable[MessageDetail], rules: PrivacyRules
) -> dict[str, MessageDetail]:
    own = tuple(
        UEIdentifier(
            kind=kind, value=value, valid_from=0, valid_to=0, evidence_key="1.0"
        )
        for kind, value in (("imsi", IMSI), ("mei", IMEISV))
    )
    result = filter_details(
        {detail.key: detail for detail in details},
        PrivacyProfile.PSEUDONYMIZED,
        secret=SECRET,
        rules=rules,
        identifiers=TraceIdentifiers(own),
    )
    return dict(result.details)


@pytest.mark.parametrize(
    ("frame", "missing"),
    [
        (183, {"gtpv2.mei"}),
        # Wireshark shows an IMSI in several fields, and each of them alone
        # is enough for layer one. Half bytes in NAS, and text in Diameter.
        (157, {"e212.imsi", "e212.assoc.imsi"}),
        (158, {"e212.imsi", "e212.assoc.imsi", "diameter.User-Name"}),
    ],
)
def test_given_field_missing_in_catalogue_when_filtered_then_no_pack(
    frame: int, missing: set[str]
) -> None:
    trace = ROOT / "test/golden/lab/4g/1a/lab-4g-1a.pcapng"
    details = _read_details(trace, frame)
    fields = {
        kind: tuple(item for item in items if item not in missing)
        for kind, items in PRIVACY.fields.items()
    }

    assert _filter_both_layers(details, PRIVACY)
    with pytest.raises(InputDataError, match="real values") as caught:
        _filter_both_layers(
            details, PRIVACY.model_copy(update={"fields": fields})
        )

    message = str(caught.value)
    assert any(field in message for field in missing)
    assert IMSI not in message
    assert IMEISV not in message


def test_given_frames_when_filtered_then_intervals_stay() -> None:
    trace = ROOT / "test/golden/lab/4g/1a/lab-4g-1a.pcapng"
    times = {
        number: frame.ts_ns
        for number, frame in enumerate(read_frames(trace), 1)
        if number in {157, 158}
    }
    details = [
        detail
        for number, ts in times.items()
        for detail in _read_details(trace, number, ts)
    ]

    result = _filter_both_layers(details, PRIVACY)

    shifts = {item.frame.ts - result[item.key].frame.ts for item in details}
    assert len(set(times.values())) == 2
    assert shifts == {
        PseudonymMapper(SECRET, PRIVACY, []).compute_time_shift() * 10**9
    }
