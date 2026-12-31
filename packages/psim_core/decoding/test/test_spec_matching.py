import base64
import json
from collections.abc import Iterator, Sequence
from typing import Any

import pytest

from psim_core.decoding.spec_matching import match_spec_ies
from psim_core.model.message_detail import DetailNode, MessageDetail
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_match_rules import SpecMatchRules
from psim_core.test.sad_contract import load_json_example

RULES = SpecMatchRules.from_document(
    {
        "schema_version": 1,
        "protocols": {
            "asn": {
                "method": "code",
                "code": [{"attr": "ie_id", "field": "asn.id"}],
                "value_fields": ["asn.value"],
                "name_prefix": "asn.",
            },
            "tlv": {
                "method": "code",
                "code": [
                    {"attr": "ie_type", "field": "tlv.type", "same": [[3, 4]]},
                    {"attr": "instance", "field": "tlv.instance", "mask": 15},
                ],
            },
            "nas": {
                "method": "octets",
                "message_type": "Message type",
                "message_type_fields": ["nas.type"],
                "spare_fields": ["nas.spare"],
            },
            "sbi": {
                "method": "json",
                "member_field": "json.member",
                "key_field": "json.key",
                "group_fields": ["json.object", "json.array"],
                "part_field": "part",
                "part_type_field": "part.type",
            },
        },
    }
)


def _node(
    field: str | None,
    offset: int,
    length: int,
    *children: dict[str, Any],
    label: str = "",
) -> dict[str, Any]:
    node = {
        "label": label or field or "group",
        "field": field,
        "kind": "field",
        "source": 0,
        "offset": offset,
        "length": length,
    }
    return node | ({"children": list(children)} if children else {})


_IE_FIELDS = {"type", "children"}


def _ie(name: str, presence: str = "O", /, **fields: Any) -> dict[str, Any]:
    own = _IE_FIELDS & fields.keys()
    return {
        "id": name,
        "name": name,
        "presence": presence,
        "attrs": {k: v for k, v in fields.items() if k not in own},
        **{key: fields[key] for key in own},
    }


def _build_entry(protocol: str, ies: Sequence[dict[str, Any]]) -> SpecEntry:
    return SpecEntry.from_document(
        {
            "schema_version": 1,
            "spec_key": "test.Message",
            "protocol": protocol,
            "name": "Message",
            "release": "Rel-19",
            "source": {"doc": "TS 0", "version": "1", "kind": "manual"},
            "ies": list(ies),
            "generated": {
                "tool_rev": "test",
                "at": "2026-12-31T00:00:00Z",
                "reviewed": False,
            },
        }
    )


def _build_detail(data: bytes, tree: Sequence[dict[str, Any]]) -> MessageDetail:
    source = {
        "id": 0,
        "name": "Frame",
        "length": len(data),
        "bytes": base64.b64encode(data).decode(),
    }
    return MessageDetail.from_document(
        load_json_example("Z02", "tree")
        | {"sources": [source], "tree": list(tree)}
    )


def _list_matches(
    nodes: Sequence[DetailNode], path: str = ""
) -> Iterator[tuple[str, str | None]]:
    for node in nodes:
        here = path
        if node.spec_ie is not None:
            here = f"{path}/{node.spec_ie}"
            yield here, node.field
        yield from _list_matches(node.children or (), here)


def _match(
    protocol: str,
    ies: Sequence[dict[str, Any]],
    data: bytes,
    tree: Sequence[dict[str, Any]],
) -> list[tuple[str, str | None]]:
    detail = match_spec_ies(
        _build_detail(data, tree), _build_entry(protocol, ies), RULES
    )
    return list(_list_matches(detail.tree))


def test_given_asn1_ie_when_matched_then_its_value_and_parts_have_ids() -> None:
    ies = [
        _ie("UE-ID", ie_id=8),
        _ie(
            "List",
            ie_id=1,
            children=[_ie("Item", ie_id=2, children=[_ie("e-RAB-ID")])],
        ),
    ]
    part = _node("asn.e_RAB_ID", 5, 1)
    item = _node(
        "asn.item",
        3,
        3,
        _node("asn.id", 3, 1),
        _node("asn.value", 4, 2, _node("asn.Item", 4, 2, part)),
    )
    tree = [
        _node(
            "asn.item", 0, 2, _node("asn.id", 0, 1), _node("asn.value", 1, 1)
        ),
        _node(
            "asn.item",
            2,
            4,
            _node("asn.id", 2, 1),
            _node("asn.value", 3, 3, _node("asn.List", 3, 3, item)),
        ),
    ]

    assert _match("asn", ies, bytes([8, 0, 1, 2, 0, 5]), tree) == [
        ("/UE-ID", "asn.value"),
        ("/List", "asn.List"),
        ("/List/Item", "asn.Item"),
        ("/List/Item/e-RAB-ID", "asn.e_RAB_ID"),
    ]


def test_given_two_numbers_when_matched_then_both_and_only_the_bits() -> None:
    ies = [
        _ie("Sender", ie_type=1, instance=0),
        _ie("Other", ie_type=1, instance=1),
        _ie("Context", ie_type=3, instance=0),
    ]
    tree = [
        _node(
            None,
            at,
            2,
            _node("tlv.type", at, 1),
            _node("tlv.instance", at + 1, 1),
        )
        for at in (0, 2, 4, 6)
    ]
    # 0xf1 has the instance in its last four bits. The type 4 is another form
    # of the type 3, and nobody knows the type 9.
    data = bytes([1, 0xF1, 1, 0, 4, 0, 9, 0])

    assert [path for path, _ in _match("tlv", ies, data, tree)] == [
        "/Other",
        "/Sender",
        "/Context",
    ]


NAS_IES = [
    _ie("Discriminator", "M", format="V", length="1/2"),
    _ie("Security", "M", format="V", length="1/2"),
    _ie("Type", "M", type="Message type", format="V", length="1"),
    _ie("Result", "M", format="V", length="1/2"),
    _ie("Spare", "M", format="V", length="1/2"),
    _ie("List", "M", format="LV", length="2-4"),
    _ie("Timer", iei="17", format="TV", length="2"),
    _ie("Flags", iei="9-", format="TV", length="1"),
]


def test_given_nas_message_when_matched_then_order_and_iei_decide() -> None:
    data = bytes([0x07, 0x42, 0x01, 2, 0xAA, 0xBB, 0x91, 0x17, 5])
    tree = [
        _node(
            "nas",
            0,
            9,
            _node("nas.sec", 0, 1, label="0000 .... = Security"),
            _node("nas.pd", 0, 1, label=".... 0111 = Discriminator"),
            _node("nas.type", 1, 1),
            _node("nas.spare", 2, 1, label="0000 .... = Spare"),
            _node(None, 2, 1, _node("nas.r", 2, 1, label=".... .001 = Result")),
            _node(None, 3, 3, label="List"),
            _node(None, 6, 1, label="Flags"),
            _node(None, 7, 2, label="Timer"),
        )
    ]

    assert _match("nas", NAS_IES, data, tree) == [
        ("/Security", "nas.sec"),
        ("/Discriminator", "nas.pd"),
        ("/Type", "nas.type"),
        ("/Spare", "nas.spare"),
        ("/Result", None),
        ("/List", None),
        ("/Flags", None),
        ("/Timer", None),
    ]


def test_given_cut_nas_message_when_matched_then_rest_has_no_id() -> None:
    head = _node("nas.pd", 0, 1, label=".... 0111 = Discriminator")
    tree = [_node("nas", 0, 2, head, _node("nas.type", 1, 1))]

    assert _match("nas", NAS_IES, bytes([7, 0x42]), tree) == [
        ("/Discriminator", "nas.pd"),
        ("/Type", "nas.type"),
    ]


def _build_json(text: str) -> tuple[bytes, dict[str, Any]]:
    """Return the tree that tshark makes of the objects and texts in JSON."""
    data = text.encode()

    def build(value: Any, start: int) -> dict[str, Any]:
        if not isinstance(value, dict):
            word = json.dumps(value).encode()
            return _node(
                "json.value.string", data.index(word, start), len(word)
            )
        members = []
        for key, item in value.items():
            name = json.dumps(key).encode()
            at = data.index(name, start)
            child = build(item, at + len(name))
            members.append(
                _node(
                    "json.member",
                    at,
                    1,
                    child,
                    _node("json.key", at, len(name)),
                )
            )
        return _node("json.object", start, 1, *members)

    return data, build(json.loads(text), 0)


def test_given_json_body_when_matched_then_paths_maps_and_values() -> None:
    ies = [
        _ie("supi", **{"in": "path"}),
        _ie("guami", children=[_ie("amfId")]),
        _ie("byDnn", type="map(DnnInfo)", children=[_ie("isDefault")]),
    ]
    data, tree = _build_json(
        '{"supi":"a","guami":{"amfId":"b"},'
        '"byDnn":{"internet":{"isDefault":"c"}},"vendor":"d"}'
    )

    # A member with the name of a parameter of the path is another thing.
    assert _match("sbi", ies, data, [tree]) == [
        ("/guami", "json.member"),
        ("/guami/amfId", "json.value.string"),
        ("/byDnn", "json.member"),
        ("/byDnn/isDefault", "json.value.string"),
    ]


def test_given_forms_of_a_body_when_matched_then_the_fitting_one() -> None:
    ies = [
        _ie("0", branch="oneOf", children=[_ie("a", children=[_ie("wrong")])]),
        _ie(
            "1",
            branch="oneOf",
            children=[_ie("a", children=[_ie("right")]), _ie("b")],
        ),
    ]
    data, tree = _build_json('{"a":{"right":"x"},"b":"y"}')

    assert [path for path, _ in _match("sbi", ies, data, [tree])] == [
        "/a",
        "/a/right",
        "/b",
    ]


def test_given_multipart_body_when_matched_then_content_type_decides() -> None:
    ies = [
        _ie("first", content_type="vnd.nas"),
        _ie("second", content_type="vnd.ngap"),
        _ie("third", content_type="vnd.ngap"),
    ]
    data = b"vnd.ngap;vnd.nas;vnd.ngap"
    tree = [
        _node("part", at, size, _node("part.type", at, size))
        for at, size in ((0, 8), (9, 7), (17, 8))
    ]

    assert [path for path, _ in _match("sbi", ies, data, tree)] == [
        "/second",
        "/first",
        "/third",
    ]


def test_given_matched_message_when_matched_again_then_same_object() -> None:
    data, tree = _build_json('{"a":"x"}')
    detail = _build_detail(data, [tree])
    entry = _build_entry("sbi", [_ie("a")])

    matched = match_spec_ies(detail, entry, RULES)

    assert matched is not detail
    assert match_spec_ies(matched, entry, RULES) is matched
    assert match_spec_ies(detail, None, RULES) is detail


@pytest.mark.parametrize("protocol", ["sbi", "unknown"])
def test_given_old_id_when_entry_has_no_such_ie_then_id_goes(
    protocol: str,
) -> None:
    data, tree = _build_json('{"a":"x"}')
    detail = match_spec_ies(
        _build_detail(data, [tree]), _build_entry("sbi", [_ie("a")]), RULES
    )

    result = match_spec_ies(detail, _build_entry(protocol, [_ie("b")]), RULES)

    assert list(_list_matches(result.tree)) == []
