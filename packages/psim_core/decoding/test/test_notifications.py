"""Test the names that come from an address in another request."""

from collections.abc import Mapping
from typing import Any

import pytest

from psim_core.decoding.notifications import NotificationNamer
from psim_core.model import MessageRecord
from psim_core.model.errors import InputDataError
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.test.signalling_samples import build_message

ADDRESS = "radio.test:5000/own/1"


def _build_rule(name: str, **changes: Any) -> dict[str, Any]:
    return {
        "operation": f"Nshop_{name}",
        "method": "POST",
        "after": ["Nshop_Create"],
        "uri": f"/{name}",
        "callbacks": [f"Nshop_on{name}"],
        "id": "callback",
    } | changes


def _build_adapter(*rules: dict[str, Any]) -> ProtocolAdapter:
    return ProtocolAdapter.from_document(
        {
            "adapter": "web",
            "transport": "tcp",
            "detect": "web",
            "message": {
                "key": ["web.method", "web.path", "web.status"],
                "operations": [],
                "notifications": {
                    "header": "x-callback",
                    "name_field": "web.name",
                    "value_field": "web.value",
                    "authority_field": "web.authority",
                    "body_field": "web.json",
                    "types": rules,
                },
            },
            "ids": {},
        }
    )


NAMER = NotificationNamer(
    [
        _build_adapter(
            _build_rule("Notify", endings=["/update", "/stop"]),
            _build_rule("Other"),
        )
    ]
)


def _give(
    frame: int, role: str = "Nshop_Notify", value: str = ADDRESS
) -> MessageRecord:
    return build_message(
        frame,
        "web.Nshop_Create",
        ids=[{"kind": "callback", "value": value, "role": role}],
    )


def _call(
    frame: int, path: str = "/own/1/stop?a=b", **attributes: str
) -> MessageRecord:
    return build_message(
        frame,
        "web.unknown",
        txn="1,1",
        kind="request",
        attrs={"method": "POST", "path": path, "authority": "Radio.test:5000"}
        | attributes,
    )


def _answer(frame: int) -> MessageRecord:
    return build_message(
        frame, "web.unknown.response", kind="response", txn="1,1"
    )


def _name(*records: MessageRecord) -> Mapping[int, MessageRecord]:
    return {record.frame: record for record in NAMER.name(records)}


@pytest.mark.parametrize("giver", [1, 9])
def test_given_known_address_when_named_then_request_and_response(
    giver: int,
) -> None:
    # The records of a trace do not have the order of their frames.
    found = _name(_answer(3), _call(2, state="on"), _give(giver))

    request, response = found[2], found[3]
    assert (request.msg_type, request.msg_name) == (
        "web.Nshop_Notify",
        "Nshop_Notify Request",
    )
    assert request.attrs == {"state": "on"}
    assert [(i.value, i.role) for i in request.ids] == [
        (ADDRESS, "Nshop_Notify")
    ]
    assert (response.msg_type, response.msg_name) == (
        "web.Nshop_Notify.response",
        "Nshop_Notify Response",
    )


@pytest.mark.parametrize(
    ("givers", "call"),
    [
        pytest.param([], _call(2), id="nobody_gave_it"),
        pytest.param([_give(1)], _call(2, "/own/1"), id="no_ending"),
        pytest.param([_give(1)], _call(2, "/own/2/stop"), id="other_path"),
        pytest.param(
            [_give(1)], _call(2, authority="core.test"), id="other_host"
        ),
        pytest.param([_give(1)], _call(2, method="PUT"), id="other_method"),
        pytest.param(
            [_give(1), _give(3, "Nshop_Other", f"{ADDRESS}/stop")],
            _call(2),
            id="two_notifications",
        ),
        pytest.param([_give(1, "Nshop_Gone")], _call(2), id="role_unknown"),
    ],
)
def test_given_no_clear_address_when_named_then_still_unknown(
    givers: list[MessageRecord], call: MessageRecord
) -> None:
    answer = _answer(4)

    found = _name(*givers, call, answer)

    assert (found[2], found[4]) == (call, answer)


def test_given_other_messages_when_named_then_all_stay() -> None:
    records = [
        _give(1),
        build_message(2, "other.unknown", kind="request"),
        build_message(3, "web.unknown"),
    ]

    assert list(_name(*records).values()) == records


@pytest.mark.parametrize(
    "rules",
    [
        (_build_rule("A"), _build_rule("A", callbacks=["x"])),
        (_build_rule("A"), _build_rule("B", callbacks=["nshop_ONa"])),
    ],
)
def test_given_name_twice_when_read_then_refused(
    rules: tuple[dict[str, Any], ...],
) -> None:
    with pytest.raises(InputDataError, match="notification_mapping"):
        _build_adapter(*rules)
