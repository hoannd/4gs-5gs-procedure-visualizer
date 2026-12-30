"""A number that the network gives again belongs to another UE (C.6.4)."""

import json
from typing import Any

import pytest

from psim_core.correlation.link_rule_set import LinkRuleSet
from psim_core.correlation.ue_correlation import (
    Correlation,
    correlate_messages,
)
from psim_core.model import LinkRules, MessageRecord
from psim_core.model.errors import InputDataError
from psim_core.test.signalling_samples import (
    SECOND,
    START,
    build_link_rules,
    build_message,
)

RELEASED = {
    "rule": "released",
    "kind": "expire",
    "on": "radio.Done",
    "expire": ["link"],
    "after": "1s",
}
GIVEN = {
    "rule": "given",
    "kind": "assign",
    "on": ["radio.Hello"],
    "id": "link",
}
SESSION = {
    "rule": "session",
    "kind": "addressed",
    "adapters": ["core"],
    "ids": ["header", "session"],
    "strength": "strong",
}
# The store and the core name one tunnel, and either can be the first.
TUNNEL = {
    "rule": "tunnel",
    "kind": "shared_value",
    "left": {"adapter": "core", "id": "tunnel"},
    "right": {"adapter": "store", "id": "path"},
    "match": ["value", "scope"],
    "strength": "strong",
}
TUNNEL_ON_RADIO = TUNNEL | {
    "rule": "tunnel-on-radio",
    "right": {"adapter": "radio", "id": "tunnel"},
}
TUNNEL_GIVEN = [
    {
        "rule": f"tunnel-given-{number}",
        "kind": "assign",
        "on": on,
        "id": kind,
    }
    for number, (on, kind) in enumerate(
        (("core.Open", "tunnel"), ("store.Open", "path"))
    )
]
NAME = {
    "rule": "name",
    "kind": "shared_value",
    "left": {"adapter": "radio", "id": "name"},
    "right": {"adapter": "radio", "id": "name"},
    "match": ["value", "scope"],
    "strength": "strong",
}
NAME_REPLACED = {
    "rule": "name-replaced",
    "kind": "replace",
    "on": "radio.Done",
    "id": "name",
}


def _build_rules(*rules: dict[str, Any]) -> LinkRuleSet:
    return LinkRuleSet(
        "1" * 12,
        (
            build_link_rules(),
            LinkRules.model_validate_json(json.dumps(rules)),
        ),
    )


def _id(
    kind: str, value: str, scope: str | None = "Office", role: str | None = None
) -> dict[str, str | None]:
    return {"kind": kind, "value": value, "scope": scope, "role": role}


def _correlate(
    records: list[MessageRecord], *rules: dict[str, Any]
) -> Correlation:
    return correlate_messages(records, _build_rules(*rules), "cr-111111111111")


def _list_owners(result: Correlation) -> list[str | None]:
    return [
        item.ue_id and item.ue_id.rpartition("-")[2] for item in result.timeline
    ]


def test_given_ended_number_when_used_again_then_other_ue() -> None:
    link = _id("link", "7")
    records = [
        build_message(1, "radio.Ask", ids=[link]),
        build_message(2, "radio.Done", at=1, ids=[link]),
        # The trace can have two messages in the wrong order.
        build_message(3, "radio.Ask", at=1.5, ids=[link]),
        build_message(4, "radio.Ask", at=2.5, ids=[link]),
    ]

    assert _list_owners(_correlate(records, RELEASED)) == ["1", "1", "1", "2"]


def test_given_answer_that_ends_when_expired_then_number_of_request_too() -> (
    None
):
    ended = {
        "rule": "closed",
        "kind": "expire",
        "on": "core.Closed",
        "expire": ["header"],
    }
    back = {
        "src_ip": "192.0.2.2",
        "dst_ip": "192.0.2.1",
        "src_port": 2000,
        "dst_port": 1000,
    }
    records = [
        build_message(
            1, "core.Close", kind="request", txn="5", ids=[_id("header", "8")]
        ),
        build_message(
            2,
            "core.Closed",
            at=1,
            kind="response",
            txn="5",
            ids=[_id("header", "9")],
            **back,
        ),
        build_message(3, "core.Ask", at=2, ids=[_id("header", "8")]),
        build_message(4, "core.Ask", at=3, ids=[_id("header", "9")]),
    ]

    result = _correlate(records, SESSION, ended)

    assert _list_owners(result) == ["1", "1", "2", "3"]


@pytest.mark.parametrize(
    ("role", "owners"),
    [("own", ["1", "1", "2"]), ("other", ["1"] * 3), (None, ["1"] * 3)],
)
def test_given_rule_with_role_when_expired_then_only_that_role(
    role: str | None, owners: list[str]
) -> None:
    # The header has no role. The message that gave the number has it.
    ended = {
        "rule": "closed",
        "kind": "expire",
        "on": "core.Closed",
        "expire": ["header"],
        "roles": ["own"],
    }
    records = [
        build_message(1, "core.Open", ids=[_id("session", "9", role=role)]),
        build_message(2, "core.Closed", at=1, ids=[_id("header", "9")]),
        build_message(3, "core.Ask", at=2, ids=[_id("header", "9")]),
    ]

    assert _list_owners(_correlate(records, SESSION, ended)) == owners


def test_given_no_end_in_trace_when_number_given_again_then_other_ue() -> None:
    link = _id("link", "7")
    records = [
        build_message(1, "radio.Hello", ids=[link]),
        build_message(2, "radio.Ask", at=1, ids=[link]),
        build_message(3, "radio.Hello", at=2, ids=[link]),
        build_message(4, "radio.Ask", at=3, ids=[link]),
    ]

    without = _correlate(records, RELEASED)
    with_rule = _correlate(records, GIVEN)

    assert _list_owners(without) == ["1"] * 4
    assert _list_owners(with_rule) == ["1", "1", "2", "2"]
    assert with_rule.quality.correlation_conflicts == 0


def test_given_same_ue_when_number_named_again_then_nothing_ends() -> None:
    number, link = _id("number", "42", None), _id("link", "7")
    records = [
        build_message(1, "radio.Hello", ids=[number, link]),
        build_message(2, "radio.Hello", at=1, ids=[number, link]),
        build_message(3, "radio.Ask", at=2, ids=[link]),
    ]

    result = _correlate(records, GIVEN)

    assert _list_owners(result) == ["1", "1", "1"]
    assert len(result.contexts[0].identifiers) == 2


@pytest.mark.parametrize("first", ["core", "store"])
def test_given_two_protocols_when_each_gives_one_value_then_joined(
    first: str,
) -> None:
    def build(start: int) -> list[MessageRecord]:
        ids = {"core": _id("tunnel", "5"), "store": _id("path", "5")}
        order = [first, *(ids.keys() - {first})]
        return [
            build_message(
                start + n, f"{name}.Open", at=start + n, ids=[ids[name]]
            )
            for n, name in enumerate(order)
        ]

    result = _correlate([*build(1), *build(3)], TUNNEL, *TUNNEL_GIVEN)

    # The second pair has the same value for another UE.
    assert _list_owners(result) == ["1", "1", "2", "2"]


def test_given_value_under_two_rules_when_given_again_then_ends_in_both() -> (
    None
):
    tunnel, path = _id("tunnel", "5"), _id("path", "5")
    records = [
        build_message(1, "store.Open", ids=[path]),
        build_message(2, "core.Open", at=1, ids=[tunnel]),
        build_message(3, "radio.Ask", at=2, ids=[tunnel]),
        # The rule between the core and the radio does not see this one.
        build_message(4, "store.Open", at=3, ids=[path]),
        build_message(5, "core.Open", at=4, ids=[tunnel]),
        build_message(6, "radio.Ask", at=5, ids=[tunnel]),
    ]

    result = _correlate(records, TUNNEL, TUNNEL_ON_RADIO, *TUNNEL_GIVEN)

    assert _list_owners(result) == ["1", "1", "1", "2", "2", "2"]


def test_given_new_name_when_confirmed_then_old_name_is_free() -> None:
    number, link = _id("number", "42", None), _id("link", "7")
    old, new = _id("name", "a"), _id("name", "b")
    records = [
        build_message(1, "radio.Ask", ids=[number, link, old]),
        build_message(2, "radio.Order", at=1, ids=[link, new]),
        # The UE can still use the old name.
        build_message(3, "radio.Ask", at=2, ids=[old]),
        build_message(4, "radio.Order", at=3, ids=[link, new]),
        build_message(5, "radio.Done", at=4, ids=[link]),
        build_message(6, "radio.Ask", at=5, ids=[old]),
        build_message(7, "radio.Ask", at=6, ids=[new]),
    ]

    result = _correlate(records, NAME, NAME_REPLACED)

    assert _list_owners(result) == ["1", "1", "1", "1", "1", "2", "1"]


def test_given_old_name_of_other_ue_when_confirmed_then_other_keeps_it() -> (
    None
):
    given = GIVEN | {"id": "name", "on": "radio.Order"}
    first, second = _id("link", "7"), _id("link", "8")
    old, new = _id("name", "a"), _id("name", "b")
    records = [
        build_message(1, "radio.Order", ids=[first, old]),
        build_message(2, "radio.Order", at=1, ids=[first, new]),
        build_message(3, "radio.Order", at=2, ids=[second, old]),
        build_message(4, "radio.Done", at=3, ids=[first]),
        build_message(5, "radio.Ask", at=4, ids=[old]),
    ]

    result = _correlate(records, NAME, NAME_REPLACED, given)

    assert _list_owners(result) == ["1", "1", "2", "1", "2"]


def test_given_contexts_that_merge_when_confirmed_then_newest_name_stays() -> (
    None
):
    number, link = _id("number", "42", None), _id("link", "7")
    old, new = _id("name", "a"), _id("name", "b")
    records = [
        build_message(1, "radio.Ask", ids=[link, old]),
        build_message(2, "radio.Ask", at=1, ids=[number, new]),
        build_message(3, "radio.Done", at=2, ids=[number, link]),
        build_message(4, "radio.Ask", at=3, ids=[new]),
        build_message(5, "radio.Ask", at=4, ids=[old]),
    ]

    result = _correlate(records, NAME, NAME_REPLACED)

    assert _list_owners(result) == ["1", "1", "1", "1", "2"]


def test_given_number_twice_for_one_ue_when_correlated_then_two_times() -> None:
    number, link = _id("number", "42", None), _id("link", "7")
    records = [
        build_message(1, "radio.Hello", ids=[number, link]),
        build_message(2, "radio.Done", at=1, ids=[link]),
        build_message(3, "radio.Hello", at=5, ids=[number, link]),
        build_message(4, "radio.Ask", at=6, ids=[link]),
    ]

    (context,) = _correlate(records, RELEASED, GIVEN).contexts

    assert [
        (item.valid_from - START, item.valid_to - START, item.evidence_key)
        for item in context.identifiers
        if item.kind == "link"
    ] == [(0, SECOND, "1.0"), (5 * SECOND, 6 * SECOND, "3.0")]


@pytest.mark.parametrize(
    "rule",
    [
        RELEASED | {"expire": ["link", "color"]},
        GIVEN | {"id": "color"},
        NAME_REPLACED | {"id": "color"},
    ],
    ids=["expire", "assign", "replace"],
)
def test_given_identifier_that_no_rule_links_when_checked_then_refused(
    rule: dict[str, Any],
) -> None:
    _build_rules(RELEASED, GIVEN | {"rule": "x"}).check()

    with pytest.raises(InputDataError, match="color"):
        _build_rules(rule).check()
