"""Test the use of the adapters with invented protocols."""

from collections.abc import Mapping
from typing import Any

import pytest

from psim_core.decoding.message_ends import MessageEndsFinder, PDUCarrier
from psim_core.decoding.message_records import (
    CarriedPDU,
    MessageRecordBuilder,
    build_name,
)
from psim_core.decoding.raw_pdu import RawPDU
from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.content_files import InterfaceRules
from psim_core.model.message_record import MessageFlag, Transport
from psim_core.model.nas_notes import CipheredReason
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.model.vocabulary import CipherState, DecodeQuality, MessageKind

RADIO, CORE, SHOP = "192.0.2.1", "192.0.2.2", "192.0.2.3"
TOPOLOGY = TopologyMap.from_document(
    {
        "schema_version": 1,
        "trace": f"sha256:{'a' * 64}",
        "nodes": [
            {"name": "Radio", "type": "radio", "addresses": [RADIO]},
            {"name": "Core", "type": ["core", "data"], "addresses": [CORE]},
            {"name": "Shop", "type": "shop", "addresses": [f"{SHOP}:80"]},
        ],
    }
)
INTERFACES = InterfaceRules.from_document(
    {
        "interfaces": [
            {"interface": "Air", "between": [["ue", "core"]]},
            {"interface": "Link", "between": [["radio", "core"]]},
            {"interface": "Bus", "among": ["core", "shop"]},
        ]
    }
).interfaces
OUTER = {
    "adapter": "outer",
    "transport": "sctp",
    "detect": "outer",
    "message": {
        "key": ["outer.code", "outer.half"],
        "types": {
            "1,0": {"type": "outer.CarryUp", "kind": "indication"},
            "2,0": {"type": "outer.CarryDown", "kind": "indication"},
            "3,0": {"type": "outer.StopRequest", "kind": "request"},
            "3,2": {"type": "outer.StopFailure", "kind": "reject"},
            "4,0": {
                "type": "outer.Reset",
                "kind": "request",
                "multi_ue": True,
            },
        },
        "keyless": {"type": "outer.Part", "kind": "indication", "name": "A"},
    },
    "ids": {
        "core_id": {"field": "outer.core_id", "scope": {"node": "core"}},
        "tunnel": {
            "field": "outer.tunnel",
            "with": "outer.address",
            "prefix": "0x",
            "omit": ["00000000"],
        },
        "raw_tunnel": {
            "field": "outer.raw_tunnel",
            "with": "outer.raw_address",
            "with_form": "address_bytes",
        },
        "first": {"field": "outer.list", "occurrence": 1, "scope": "sender"},
        "to": {"field": "outer.to", "scope": "receiver"},
        "plan": {
            "field": "outer.plan",
            "role_from": "outer.plan_kind",
            "roles": {"7": "gold"},
        },
        "member": [
            {
                "field": "outer.member",
                "template": "m-{outer.club}-{value}/{outer.club}",
            },
            {"field": "outer.badge", "pattern": "^badge (.+)$"},
        ],
    },
    "txn": ["outer.number"],
    "cause": {
        "fields": ["outer.group_a", "outer.group_b"],
        "accept": ["0"],
        "names": {"outer.group_b": {"4": "too-late"}},
    },
    "attrs": {
        "place": "outer.place",
        "mode": {"field": "outer.mode", "map": {"65": "fast"}},
        "size": {"field": "outer.text", "pattern": "^/size:(.*)$"},
    },
    "direction": {"uplink": ["1,0"], "downlink": ["2,0"]},
}
INNER = {
    "adapter": "inner",
    "transport": "nested",
    "detect": "inner",
    "message": {
        "key": ["inner.type"],
        "types": {"9": {"type": "inner.Hello", "kind": "request"}},
        "rules": [
            {
                "when": {"inner.type": "9", "inner.mode": "1"},
                "set": {"type": "inner.HelloAgain", "kind": "request"},
            }
        ],
        "ciphered": {
            "type": "inner.ciphered",
            "kind": "indication",
            "name": "Ciphered message",
        },
    },
    "ids": {},
}
WEB = {
    "adapter": "web",
    "transport": "tcp",
    "detect": "web",
    "message": {
        "key": ["web.method", "web.path", "web.status"],
        "operations": [
            {
                "method": "POST",
                "path": "/n-shop/v1/orders/{order}/change",
                "operation": "Nshop_Change",
                "ids": ["order"],
            },
            {
                "method": "POST",
                "path": "/n-shop/v1/orders",
                "operation": "Nshop_Create",
            },
        ],
        "notifications": {
            "header": "x-callback",
            "name_field": "web.name",
            "value_field": "web.value",
            "authority_field": "web.authority",
            "body_field": "web.json",
            "types": [
                {
                    "operation": "Nshop_Notify",
                    "method": "POST",
                    "after": ["Nshop_Create"],
                    "uri": "/notifyUri",
                    "endings": ["/update", "/stop"],
                    "callbacks": ["Nshop_onChange"],
                    "id": "callback",
                },
                {
                    "operation": "Nshop_NodeNotify",
                    "method": "POST",
                    "after": ["Nshop_Create"],
                    "uri": "/nodeUri",
                    "callbacks": ["Nshop_onNode"],
                },
            ],
        },
        "parts": {
            "field": "web.frame",
            "start": ["1"],
            "body": ["0"],
            "last": "web.end",
        },
        "keyless": {"type": "web.unread", "kind": "request"},
        "lost": {"field": "web.name", "value": "?", "body_field": "web.json"},
    },
    "ids": {"order": {"field": "web.order", "scope": "server"}},
    "txn": ["web.connection", "web.stream"],
    "cause": {"fields": ["web.status"], "accept": ["200"]},
    "attrs": {"state": {"field": "web.json", "pattern": "^/state:(.*)$"}},
    "nested": [
        {
            "field": "web.part",
            "adapter": "outer",
            "elements": {
                "field": "web.json",
                "pattern": "^/kind[0-9]?:(.+)$",
                "names": {"SETUP": "Setup Element"},
            },
        }
    ],
}


def _carry(  # noqa: PLR0913 - one for each part of a PDU
    protocol: str,
    fields: Mapping[str, str | tuple[str, ...]],
    *,
    place: tuple[int, int, int | None] = (1, 0, None),
    ends: tuple[str, str] = (RADIO, CORE),
    ciphered: bool = False,
    reason: CipheredReason | None = None,
    malformed: bool = False,
    unknown: bool = False,
    length: int | None = None,
    **carrier: Any,
) -> CarriedPDU:
    frame, sub, parent = place
    return CarriedPDU(
        RawPDU(
            frame=frame,
            sub=sub,
            parent_sub=parent,
            protocol=protocol,
            is_ciphered=ciphered,
            cipher_reason=reason,
            is_malformed=malformed,
            decode_quality=(
                DecodeQuality.PARTIAL if malformed else DecodeQuality.FULL
            ),
            carrier={},
            fields={
                name: (value,) if isinstance(value, str) else value
                for name, value in fields.items()
            },
            length=length,
            has_unknown_element=unknown,
        ),
        PDUCarrier(
            ts=frame * 1000,
            capture_point=0,
            src_ip=ends[0],
            dst_ip=ends[1],
            src_port=80 if ends[0] == SHOP else 5000,
            dst_port=80 if ends[1] == SHOP else 5001,
            transport=Transport.TCP,
            **carrier,
        ),
    )


def _build(*pdus: CarriedPDU) -> dict[str, MessageRecord]:
    builder = MessageRecordBuilder(
        [ProtocolAdapter.from_document(d) for d in (OUTER, INNER, WEB)],
        MessageEndsFinder(TOPOLOGY, INTERFACES),
    )
    return {record.key: record for record in builder.build(pdus)}


def _build_one(*pdus: CarriedPDU) -> MessageRecord:
    (record,) = _build(*pdus).values()
    return record


def test_given_key_fields_when_built_then_standard_name_and_ends() -> None:
    record = _build_one(
        _carry("outer", {"outer.code": "0x03", "outer.half": "0"})
    )

    assert record.msg_type == "outer.StopRequest"
    assert record.msg_name == "Stop Request"
    assert record.msg_code == "3,0"
    assert record.kind is MessageKind.REQUEST
    assert (record.src_node, record.dst_node) == ("Radio", "Core")
    assert record.interface == "Link"
    assert record.conn_id == "tcp:192.0.2.1:5000-192.0.2.2:5001"


def test_given_identifier_rules_when_built_then_values_and_scopes() -> None:
    record = _build_one(
        _carry(
            "outer",
            {
                "outer.code": "3",
                "outer.half": "0",
                "outer.core_id": ("1", "1"),
                "outer.tunnel": ("00:00:03:3a", "00000000", "00000007"),
                "outer.address": ("192.0.2.8", "192.0.2.8", "192.0.2.9"),
                "outer.list": ("5", "6"),
                "outer.to": "8",
                "outer.plan": ("x", "y"),
                "outer.plan_kind": ("0x07", "9"),
            },
        )
    )

    assert [(i.kind, i.value, i.role, i.scope) for i in record.ids] == [
        # The same value twice is one identifier.
        ("core_id", "1", None, "Core"),
        ("tunnel", "0x0000033a", None, "192.0.2.8"),
        ("tunnel", "0x00000007", None, "192.0.2.9"),
        ("first", "5", None, RADIO),
        ("to", "8", None, CORE),
        ("plan", "x", "gold", None),
        ("plan", "y", "9", None),
    ]


@pytest.mark.parametrize(
    ("address", "scope"),
    [
        ("c0000208", "192.0.2.8"),
        ("c0:00:02:08", "192.0.2.8"),
        ("20010db8" + "0" * 23 + "1", "2001:db8::1"),
        # A node with both versions gives IPv4 first.
        ("c0000208" + "20010db8" + "0" * 23 + "1", "192.0.2.8"),
        ("c000", None),
    ],
)
def test_given_bytes_of_address_when_built_then_scope_is_readable(
    address: str, scope: str | None
) -> None:
    record = _build_one(
        _carry(
            "outer",
            {"outer.raw_tunnel": "7", "outer.raw_address": address},
        )
    )

    assert [(i.kind, i.value, i.scope) for i in record.ids] == [
        ("raw_tunnel", "7", scope)
    ]


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        # Bytes have no colons, and the first value of another field counts.
        (
            {"outer.member": "0a:1b", "outer.club": ("5", "6")},
            ["m-5-0a1b/5"],
        ),
        # Without one part, the name would be the one of nobody.
        ({"outer.member": "7"}, []),
        ({"outer.badge": ("badge 9", "ticket 8")}, ["9"]),
        (
            {"outer.member": "7", "outer.club": "5", "outer.badge": "badge 9"},
            ["m-5-7/5", "9"],
        ),
    ],
)
def test_given_identifier_with_sources_when_built_then_each_source_counts(
    fields: dict[str, Any], expected: list[str]
) -> None:
    record = _build_one(
        _carry("outer", {"outer.code": "3", "outer.half": "0"} | fields)
    )

    assert [(i.kind, i.value) for i in record.ids] == [
        ("member", value) for value in expected
    ]


def test_given_attribute_rules_when_built_then_names_and_parts() -> None:
    record = _build_one(
        _carry(
            "outer",
            {
                "outer.code": "3",
                "outer.half": "0",
                "outer.place": "True",
                "outer.mode": "0x41",
                "outer.text": ("/color:red", "/size:10"),
                "outer.number": "77",
            },
        )
    )

    assert record.attrs == {"place": "1", "mode": "fast", "size": "10"}
    assert record.txn == "77"


@pytest.mark.parametrize(
    ("fields", "cause", "cause_class"),
    [
        ({"outer.half": "2", "outer.group_a": "0"}, "0", "accept"),
        ({"outer.half": "2", "outer.group_a": "5"}, "5", "reject"),
        (
            {"outer.half": "2", "outer.group_b": "4"},
            "group_b:too-late",
            "reject",
        ),
        ({"outer.half": "2", "outer.group_b": "6"}, "group_b:6", "reject"),
        # In a request, a cause is a reason.
        ({"outer.half": "0", "outer.group_a": "5"}, "5", None),
        ({"outer.half": "2"}, None, None),
    ],
)
def test_given_cause_when_built_then_name_and_class(
    fields: dict[str, str], cause: str | None, cause_class: str | None
) -> None:
    record = _build_one(_carry("outer", {"outer.code": "3", **fields}))

    assert (record.cause, record.cause_class) == (cause, cause_class)


@pytest.mark.parametrize(
    ("code", "ends", "direction"),
    [
        ("1", ("ue", "Core"), "uplink"),
        ("2", ("Core", "ue"), "downlink"),
    ],
)
def test_given_forwarded_message_when_built_then_ue_is_one_end(
    code: str, ends: tuple[str, str], direction: str
) -> None:
    addresses = (RADIO, CORE) if code == "1" else (CORE, RADIO)
    records = _build(
        _carry(
            "outer", {"outer.code": code, "outer.half": "0"}, ends=addresses
        ),
        _carry("inner", {"inner.type": "9"}, place=(1, 1, 0), ends=addresses),
        # The direction goes down to every level.
        _carry("inner", {"inner.type": "8"}, place=(1, 2, 1), ends=addresses),
    )

    for key, parent in (("1.1", "1.0"), ("1.2", "1.1")):
        record = records[key]
        assert (record.src_node, record.dst_node) == ends
        assert record.interface == "Air"
        assert record.attrs == {"direction": direction}
        assert record.parent_key == parent
    assert records["1.0"].interface == "Link"
    assert records["1.2"].msg_type == "inner.unknown"
    assert records["1.2"].msg_code == "8"


def test_given_rule_that_fits_when_built_then_rule_wins() -> None:
    record = _build_one(
        _carry("inner", {"inner.type": "9", "inner.mode": "True"})
    )

    assert record.msg_type == "inner.HelloAgain"


def test_given_ciphered_message_when_built_then_no_type_is_guessed() -> None:
    record = _build_one(
        _carry(
            "inner",
            {"inner.type": "9"},
            ciphered=True,
            reason=CipheredReason.NO_KEY,
        )
    )

    assert record.msg_type == "inner.ciphered"
    assert record.msg_code is None
    assert record.cipher_state is CipherState.CIPHERED
    assert record.cipher_reason is CipheredReason.NO_KEY
    assert record.decode_quality is DecodeQuality.FULL


def test_given_protocol_without_adapter_when_built_then_unknown() -> None:
    record = _build_one(_carry("other", {}))

    assert (record.protocol, record.msg_type) == ("other", "other.unknown")
    assert (record.src_node, record.interface) == ("Radio", "Link")


def test_given_no_key_field_when_built_then_keyless_name() -> None:
    record = _build_one(_carry("outer", {"outer.core_id": "1"}))

    assert (record.msg_type, record.msg_name) == ("outer.Part", "A")


def test_given_damaged_and_repeated_frame_when_built_then_flags() -> None:
    record = _build_one(
        _carry(
            "outer",
            {"outer.code": "1", "outer.half": "0"},
            malformed=True,
            is_truncated=True,
            is_retransmission=True,
        )
    )

    assert set(record.flags) == {
        MessageFlag.MALFORMED,
        MessageFlag.TRUNCATED,
        MessageFlag.RETRANS,
    }
    assert record.decode_quality is DecodeQuality.PARTIAL


def test_given_message_about_many_ues_when_built_then_flags_in_order() -> None:
    record = _build_one(
        _carry(
            "outer",
            {"outer.code": "4", "outer.half": "0", "outer.list": ("5", "6")},
            unknown=True,
            length=12,
            is_retransmission=True,
        )
    )

    assert record.msg_type == "outer.Reset"
    assert record.flags == (
        MessageFlag.RETRANS,
        MessageFlag.MULTI_UE,
        MessageFlag.UNKNOWN_IE,
    )
    assert record.len == 12


def test_given_address_without_node_when_built_then_ends_are_unknown() -> None:
    record = _build_one(
        _carry("inner", {"inner.type": "9"}, ends=("192.0.2.77", CORE))
    )

    assert (record.src_node, record.dst_node) == (None, "Core")
    assert record.interface is None


STREAM = {"web.connection": "4", "web.stream": "3"}
PATH = "/n-shop/v1/orders/7/change"
REQUEST = {
    **STREAM,
    "web.frame": "1",
    "web.end": "0",
    "web.method": "POST",
    "web.path": PATH,
}
ANSWER = (SHOP, CORE)


def test_given_message_in_parts_when_built_then_one_record_each_way() -> None:
    records = _build(
        _carry("web", REQUEST, ends=(CORE, SHOP)),
        _carry(
            "web",
            {
                **STREAM,
                "web.frame": "0",
                "web.end": "1",
                "web.json": "/state:off",
            },
            place=(3, 1, None),
            ends=(CORE, SHOP),
        ),
        _carry(
            "inner", {"inner.type": "9"}, place=(3, 2, 1), ends=(CORE, SHOP)
        ),
        # Not a part of a message.
        _carry("web", {**STREAM, "web.frame": "8"}, place=(4, 0, None)),
        _carry(
            "web",
            {**STREAM, "web.frame": "1", "web.end": "1", "web.status": "200"},
            place=(5, 0, None),
            ends=ANSWER,
        ),
    )

    assert records.keys() == {"1.0", "3.2", "5.0"}
    request, response = records["1.0"], records["5.0"]
    assert request.msg_type == "web.Nshop_Change"
    assert request.msg_name == "Nshop_Change Request"
    assert request.msg_code == "POST /n-shop/v1/orders/{order}/change"
    assert request.attrs == {"api_version": "v1", "state": "off"}
    assert (request.body_frame, request.body_sub) == (3, 1)
    # The server gives the identifier, so its name is the scope.
    assert [(i.kind, i.value, i.scope) for i in request.ids] == [
        ("order", "7", "Shop")
    ]
    assert response.msg_type == "web.Nshop_Change.response"
    assert (response.kind, response.cause_class) == ("response", "accept")
    assert request.txn == response.txn == "4,3"
    # The PDU in the body belongs to the message, and keeps its two ends.
    nested = records["3.2"]
    assert nested.parent_key == "1.0"
    assert (nested.dst_node, nested.interface) == ("Shop", "Bus")
    assert "direction" not in nested.attrs


def test_given_refusal_when_built_then_kind_is_reject() -> None:
    records = _build(
        _carry("web", {**REQUEST, "web.end": "1"}, ends=(CORE, SHOP)),
        _carry(
            "web",
            {**STREAM, "web.frame": "1", "web.end": "1", "web.status": "404"},
            place=(2, 0, None),
            ends=ANSWER,
        ),
    )

    assert (records["2.0"].kind, records["2.0"].cause_class) == (
        "reject",
        "reject",
    )


def test_given_path_outside_the_table_when_built_then_path_is_kept() -> None:
    record = _build_one(
        _carry("web", {**REQUEST, "web.end": "1", "web.path": "/n-shop/x"})
    )

    assert record.msg_type == "web.unknown"
    assert record.attrs == {"method": "POST", "path": "/n-shop/x"}


def _notify(headers: Mapping[str, str], path: str) -> CarriedPDU:
    return _carry(
        "web",
        {
            **REQUEST,
            "web.end": "1",
            "web.path": path,
            "web.authority": "Radio.test:5000",
            "web.name": tuple(headers),
            "web.value": tuple(headers.values()),
        },
    )


@pytest.mark.parametrize(
    "value", ["Nshop_Notify", "nshop_ONCHANGE; apiversion=2"]
)
def test_given_header_of_notification_when_built_then_it_gives_the_name(
    value: str,
) -> None:
    record = _build_one(
        _notify({"a": "", "x-callback": value}, "/own/1/stop?a=b")
    )

    assert (record.msg_type, record.msg_name) == (
        "web.Nshop_Notify",
        "Nshop_Notify Request",
    )
    assert record.attrs == {}
    (address,) = record.ids
    assert (address.kind, address.value, address.role) == (
        "callback",
        "radio.test:5000/own/1",
        "Nshop_Notify",
    )


def test_given_notification_to_a_node_when_built_then_no_identifier() -> None:
    record = _build_one(_notify({"x-callback": "Nshop_onNode"}, "/own"))

    assert (record.msg_type, record.ids) == ("web.Nshop_NodeNotify", ())


@pytest.mark.parametrize(
    ("headers", "quality"),
    [
        ({"x-callback": "Nshop_Other"}, DecodeQuality.FULL),
        ({"?": "?"}, DecodeQuality.PARTIAL),
    ],
)
def test_given_header_without_a_rule_when_built_then_name_is_unknown(
    headers: Mapping[str, str], quality: DecodeQuality
) -> None:
    record = _build_one(_notify(headers, "/own"))

    assert (record.msg_type, record.decode_quality) == ("web.unknown", quality)
    assert record.attrs == {
        "method": "POST",
        "path": "/own",
        "authority": "Radio.test:5000",
    } | ({"callback": "Nshop_Other"} if "x-callback" in headers else {})


def test_given_request_with_addresses_when_built_then_those_of_a_ue() -> None:
    body = (
        "/notifyUri:http://Radio.test:5000/own/1",
        "/nodeUri:http://radio.test:5000/node",
        "/notifyUri:none",
    )
    record = _build_one(
        _carry(
            "web",
            {
                **REQUEST,
                "web.end": "1",
                "web.path": "/n-shop/v1/orders",
                "web.json": body,
            },
        )
    )

    assert [(i.kind, i.value, i.role) for i in record.ids] == [
        ("callback", "radio.test:5000/own/1", "Nshop_Notify")
    ]


@pytest.mark.parametrize(
    ("body", "name", "code"),
    [
        (("/kind:SETUP",), "Setup Element", "SETUP"),
        (("/kind:OTHER",), "A", "OTHER"),
        (("/kind:SETUP", "/kind2:OTHER"), "A", None),
        ((), "A", None),
    ],
)
def test_given_element_in_a_body_when_built_then_body_gives_its_name(
    body: tuple[str, ...], name: str, code: str | None
) -> None:
    records = _build(
        _carry("web", {**REQUEST, "web.end": "1", "web.json": body}),
        _carry("outer", {"outer.tunnel": "7"}, place=(1, 1, 0)),
    )

    element = records["1.1"]
    assert (element.msg_type, element.msg_name, element.msg_code) == (
        "outer.Part",
        name,
        code,
    )


def test_given_start_of_connection_lost_when_built_then_flag_says_so() -> None:
    records = _build(
        _carry("web", {**STREAM, "web.frame": "1", "web.end": "1"}),
        _carry(
            "web",
            {**STREAM, "web.frame": "1", "web.end": "1", "web.status": "200"},
            place=(2, 0, None),
            ends=ANSWER,
        ),
    )

    for record in records.values():
        assert record.decode_quality is DecodeQuality.PARTIAL
        assert record.flags == (MessageFlag.HPACK_MISSING,)
    assert records["1.0"].msg_type == "web.unread"


def test_given_response_without_request_when_built_then_unknown() -> None:
    record = _build_one(
        _carry(
            "web",
            {**STREAM, "web.frame": "1", "web.end": "1", "web.status": "200"},
            ends=ANSWER,
        )
    )

    assert (record.msg_type, record.kind) == ("web.unknown", "response")
    assert record.cause == "200"
    # Nobody knows what it answers, but all its headers are there.
    assert record.decode_quality is DecodeQuality.PARTIAL
    assert record.flags == ()


def test_given_lost_method_when_built_then_path_is_kept_and_no_name() -> None:
    fields = {name: v for name, v in REQUEST.items() if name != "web.method"}
    record = _build_one(
        _carry("web", {**fields, "web.name": ("?", "path"), "web.end": "1"})
    )

    # One operation of the table has this path, but that is no proof.
    assert record.msg_type == "web.unread"
    assert record.attrs == {"path": REQUEST["web.path"]}
    assert record.decode_quality is DecodeQuality.PARTIAL
    assert record.flags == (MessageFlag.HPACK_MISSING,)


def test_given_lost_status_when_built_then_still_a_response() -> None:
    records = _build(
        _carry("web", {**REQUEST, "web.end": "1"}, ends=(CORE, SHOP)),
        _carry(
            "web",
            {**STREAM, "web.frame": "1", "web.end": "1", "web.name": "?"},
            place=(2, 0, None),
            ends=ANSWER,
        ),
    )

    response = records["2.0"]
    assert response.msg_type == "web.Nshop_Change.response"
    assert (response.kind, response.cause) == ("response", None)
    assert response.decode_quality is DecodeQuality.PARTIAL
    assert response.flags == (MessageFlag.HPACK_MISSING,)


@pytest.mark.parametrize(
    ("body", "quality"),
    [
        pytest.param(None, DecodeQuality.FULL, id="no_body"),
        pytest.param({"web.json": "/a:b"}, DecodeQuality.FULL, id="read"),
        pytest.param({}, DecodeQuality.PARTIAL, id="not_read"),
    ],
)
def test_given_other_header_lost_when_built_then_body_decides(
    body: dict[str, str] | None, quality: DecodeQuality
) -> None:
    start: dict[str, str | tuple[str, ...]] = {
        **REQUEST,
        "web.name": ("method", "?"),
    }
    if body is None:
        start["web.end"] = "1"
    parts = [_carry("web", start)]
    if body is not None:
        parts.append(
            _carry(
                "web",
                {**STREAM, "web.frame": "0", "web.end": "1", **body},
                place=(2, 0, None),
            )
        )

    record = _build_one(*parts)

    assert record.msg_type == "web.Nshop_Change"
    assert record.decode_quality is quality
    assert record.flags == (MessageFlag.HPACK_MISSING,)


BODY = {**STREAM, "web.frame": "0", "web.end": "0", "web.json": "/a:b"}


def test_given_trace_that_ends_early_when_built_then_message_is_there() -> None:
    record = _build_one(
        _carry("web", REQUEST, length=30),
        _carry("web", BODY, place=(2, 0, None), length=9),
    )

    assert record.msg_type == "web.Nshop_Change"
    assert record.flags == (MessageFlag.UNREASSEMBLED,)
    assert record.len == 39


@pytest.mark.parametrize(("last", "length"), [(5, 44), (None, None)])
def test_given_message_in_parts_when_built_then_length_of_all_parts(
    last: int | None, length: int | None
) -> None:
    end = {**BODY, "web.end": "1"}

    record = _build_one(
        _carry("web", REQUEST, length=30),
        _carry("web", BODY, place=(2, 0, None), length=9, unknown=True),
        _carry("web", end, place=(3, 0, None), length=last),
    )

    assert record.len == length
    assert record.flags == (MessageFlag.UNKNOWN_IE,)


def test_given_body_without_start_when_built_then_only_nested_message() -> None:
    record = _build_one(
        _carry("web", {**STREAM, "web.frame": "0", "web.end": "1"}),
        _carry("inner", {"inner.type": "9"}, place=(1, 1, 0)),
    )

    assert record.key == "1.1"
    assert record.parent_key is None


@pytest.mark.parametrize(
    ("message_type", "name"),
    [
        ("outer.UEContextReleaseRequest", "UE Context Release Request"),
        ("a.b.CreditControlAnswer", "Credit Control Answer"),
        ("outer.Paging", "Paging"),
    ],
)
def test_given_standard_name_when_split_then_words(
    message_type: str, name: str
) -> None:
    assert build_name(message_type) == name
