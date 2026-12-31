import pytest

from psim_core.decoding.spec_matcher import SpecMatcher
from psim_core.model.message_detail import MessageDetail
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_match_rules import CodeMatching, CodePart
from psim_core.test.fake_spec_entries_adapter import FakeSpecEntriesAdapter
from psim_core.test.sad_contract import load_json_example

RULE = CodeMatching(
    method="code", code=(CodePart(attr="ie_type", field="t.type"),)
)


def _build_entry(
    form: str, ie_id: str, direction: str | None = None
) -> SpecEntry:
    return SpecEntry.from_document(
        {
            "schema_version": 1,
            "spec_key": f"t.Detach{form}",
            "protocol": "t",
            "name": "Detach",
            "release": "Rel-19",
            "direction": direction,
            "source": {"doc": "TS 0", "version": "1", "kind": "manual"},
            "ies": [
                {
                    "id": ie_id,
                    "name": ie_id,
                    "presence": "M",
                    "attrs": {"ie_type": 1},
                }
            ],
            "generated": {
                "tool_rev": "test",
                "at": "2026-12-31T00:00:00Z",
                "reviewed": False,
            },
        }
    )


FORMS = (
    _build_entry(".ByNetwork", "from-network", "network to UE"),
    _build_entry(".ByUE", "from-ue", "UE to Network"),
)


def _build_detail(src_node: str, cipher_state: str = "plain") -> MessageDetail:
    document = load_json_example("Z02", "tree")
    place = {"kind": "field", "source": 0, "offset": 0, "length": 1}
    child = place | {"label": "Type", "field": "t.type"}
    return MessageDetail.from_document(
        document
        | {
            "summary": document["summary"]
            | {"msg_type": "t.Detach", "src_node": src_node},
            "cipher_state": cipher_state,
            "sources": [
                {"id": 0, "name": "Frame", "length": 1, "bytes": "AQ=="}
            ],
            "tree": [
                place | {"label": "IE", "field": None, "children": [child]}
            ],
        }
    )


@pytest.mark.parametrize(
    ("src_node", "expected"), [("ue", "from-ue"), ("mme", "from-network")]
)
def test_given_one_name_in_two_directions_when_matched_then_sender_decides(
    src_node: str, expected: str
) -> None:
    matcher = SpecMatcher(FakeSpecEntriesAdapter({"t": RULE}, FORMS))

    assert matcher.match(_build_detail(src_node)).tree[0].spec_ie == expected


def test_given_entry_of_its_own_when_matched_then_no_direction_needed() -> None:
    entry = _build_entry("", "own")
    matcher = SpecMatcher(FakeSpecEntriesAdapter({"t": RULE}, (entry,)))

    assert matcher.match(_build_detail("ue")).tree[0].spec_ie == "own"


def test_given_ciphered_message_when_matched_then_no_id() -> None:
    matcher = SpecMatcher(FakeSpecEntriesAdapter({"t": RULE}, FORMS))
    detail = _build_detail("ue", "ciphered")

    assert matcher.match(detail) is detail


def test_given_form_without_direction_when_matched_then_no_id() -> None:
    entry = _build_entry(".response", "answer", "SMF to NF Service Consumer")
    matcher = SpecMatcher(FakeSpecEntriesAdapter({"t": RULE}, (entry,)))
    detail = _build_detail("mme")

    assert matcher.match(detail) is detail
