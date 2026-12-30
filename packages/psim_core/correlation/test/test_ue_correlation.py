import json
import random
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
    build_link_rules,
    build_message,
    build_release,
)

REVISION = "cr-111111111111"
SESSION = {
    "rule": "session",
    "kind": "addressed",
    "adapters": ["core"],
    "ids": ["header", "session"],
    "roles": ["control"],
    "strength": "strong",
}
TUNNEL = {
    "rule": "tunnel",
    "kind": "shared_value",
    "left": {"adapter": "radio", "id": "tunnel"},
    "right": {"adapter": "core", "id": "session", "role": "user"},
    "match": ["value", "address"],
    "strength": "strong",
}
RULES = LinkRuleSet(
    "1" * 12,
    (
        build_link_rules(),
        LinkRules.model_validate_json(json.dumps([SESSION, TUNNEL])),
    ),
)


def _id(
    kind: str, value: str, scope: str | None = None, role: str | None = None
) -> dict[str, str | None]:
    return {"kind": kind, "value": value, "scope": scope, "role": role}


def _correlate(*records: MessageRecord) -> Correlation:
    return correlate_messages(records, RULES, REVISION)


def _list_owners(result: Correlation) -> dict[str, str | None]:
    return {
        item.message_key: item.ue_id and item.ue_id.rpartition("-")[2]
        for item in result.timeline
    }


def _build_two_subscribers() -> list[MessageRecord]:
    """Build two UEs whose connections later have the same number."""
    link = _id("link", "7", "Office")
    return [
        build_message(1, "radio.Hello", ids=[_id("number", "42"), link]),
        build_message(2, "radio.Ask", at=1, ids=[link]),
        build_message(3, "radio.Hello", at=2, ids=[_id("number", "43"), link]),
        build_message(4, "radio.Ask", at=3, ids=[link]),
        build_message(5, "core.Hello", at=4, ids=[_id("number", "42")]),
    ]


def test_given_one_ue_when_correlated_then_answer_and_nested_belong() -> None:
    nested = build_message(4, "radio.Inner", at=0.3, sub=1, parent_sub=0)
    alone = build_message(9, "core.Test", at=0.35, kind="request", txn="6")

    result = _correlate(*build_release(), nested, alone)

    assert {item.message_key: item.link for item in result.timeline} == {
        "1.0": "same_message",
        "2.0": "addressed",
        "3.0": "request_response",
        "4.0": "addressed",
        "4.1": "same_message",
        "5.0": "addressed",
        "9.0": None,
    }
    (context,) = result.contexts
    assert context.ue_id == "ue-111111111111-1"
    assert context.interfaces == {"Core": 2, "Radio": 4}
    (link,) = context.identifiers
    assert link.evidence_key == "1.0"
    assert (link.valid_from, link.valid_to) == (
        context.first_ts,
        context.last_ts,
    )
    # The connection has no subscriber. The answer has no identifier.
    assert result.quality.model_dump() == {
        "contexts": 1,
        "orphan_messages": 4,
        "correlation_conflicts": 0,
        "node_messages": 1,
        "weak_links": 0,
    }


def test_given_two_contexts_when_one_message_has_both_then_merged() -> None:
    result = _correlate(
        build_message(1, "radio.Hello", ids=[_id("link", "7", "Office")]),
        build_message(2, "core.Hello", at=1, ids=[_id("number", "42")]),
        build_message(3, "radio.Test", at=2, ids=[]),
        build_message(
            4,
            "radio.Ask",
            at=3,
            ids=[_id("link", "7", "Office"), _id("number", "42")],
        ),
    )

    (context,) = result.contexts
    assert context.merged_from == ("2.0 link 4.0",)
    assert _list_owners(result) == {
        "1.0": "1",
        "2.0": "1",
        "3.0": None,
        "4.0": "1",
    }
    assert result.quality.orphan_messages == 0


def test_given_two_subscribers_when_one_connection_then_never_merged() -> None:
    result = _correlate(*_build_two_subscribers())

    # The newest UE has the number of the connection.
    assert _list_owners(result) == {
        "1.0": "1",
        "2.0": "1",
        "3.0": "2",
        "4.0": "2",
        "5.0": "1",
    }
    assert [context.conflicts for context in result.contexts] == [
        ("ue-111111111111-2 link 3.0",),
        ("ue-111111111111-1 link 3.0",),
    ]
    assert result.quality.correlation_conflicts == 1


def test_given_subscribers_when_context_links_both_then_first_has_it() -> None:
    first, second = _id("link", "7", "Office"), _id("link", "8", "Office")

    result = _correlate(
        build_message(1, "radio.Hello", ids=[_id("number", "42"), first]),
        build_message(2, "radio.Hello", at=1, ids=[_id("number", "43")]),
        build_message(3, "radio.Ask", at=2, ids=[first, second]),
        build_message(4, "radio.Ask", at=3, ids=[second, _id("number", "43")]),
    )

    assert _list_owners(result) == {
        "1.0": "1",
        "2.0": "2",
        "3.0": "1",
        "4.0": "2",
    }
    assert result.quality.correlation_conflicts == 1


def test_given_message_with_two_subscribers_when_correlated_then_conflict() -> (
    None
):
    both = [_id("number", "42"), _id("number", "43")]

    result = _correlate(
        build_message(1, "radio.Hello", ids=[_id("number", "43")]),
        build_message(2, "radio.Hello", at=1, ids=both),
    )

    assert _list_owners(result) == {"1.0": "1", "2.0": "2"}
    assert result.quality.correlation_conflicts == 1


def test_given_two_unknown_subscribers_in_one_message_then_first_has_it() -> (
    None
):
    both = [_id("number", "42"), _id("number", "43")]

    result = _correlate(build_message(1, "radio.Hello", ids=both))

    assert _list_owners(result) == {"1.0": "1"}
    assert result.quality.correlation_conflicts == 1


def test_given_any_order_when_correlated_then_same_result() -> None:
    records = [*_build_two_subscribers(), *build_release()[2:3]]
    expected = _correlate(*records)

    for seed in range(20):
        random.Random(seed).shuffle(records)  # noqa: S311 - only an order

        assert _correlate(*records) == expected


def test_given_order_of_files_changes_when_correlated_then_same_owners() -> (
    None
):
    # Two files have a frame at the same time, so S1 can number them in both
    # ways. The UE is the same.
    number, link = _id("number", "42"), _id("link", "7", "Office")

    def correlate(radio: int, core: int) -> set[tuple[str | None, int]]:
        result = _correlate(
            build_message(radio, "radio.Hello", ids=[number, link]),
            build_message(core, "core.Hello", ids=[link]),
            build_message(3, "radio.Hello", at=1, ids=[_id("number", "43")]),
        )
        return {(c.ue_id, len(c.identifiers)) for c in result.contexts}

    assert correlate(1, 2) == correlate(2, 1)


def test_given_two_ues_with_one_transaction_when_nested_then_apart() -> None:
    # Each UE counts its own transactions, on one connection of the nodes.
    def build(frame: int, link: str, **changes: Any) -> list[MessageRecord]:
        return [
            build_message(
                frame,
                "radio.Carry",
                at=frame,
                ids=[_id("link", link, "Office")],
                **changes,
            ),
            build_message(
                frame,
                "radio.Inner",
                at=frame,
                sub=1,
                parent_sub=0,
                **({"txn": "1", "kind": "request"} | changes),
            ),
        ]

    answer = {
        "src_ip": "192.0.2.2",
        "dst_ip": "192.0.2.1",
        "src_port": 2000,
        "dst_port": 1000,
    }
    result = _correlate(
        *build(1, "7"),
        *build(2, "8"),
        *build(3, "7", kind="response", **answer),
    )

    assert _list_owners(result) == {
        "1.0": "1",
        "1.1": "1",
        "2.0": "2",
        "2.1": "2",
        "3.0": "1",
        "3.1": "1",
    }


def test_given_reused_number_when_answered_then_last_request_counts() -> None:
    release = build_release()
    other = release[1].model_copy(update={"ids": ()})
    # The number 5 comes back later, for a message of no UE.
    later = [
        record.model_copy(update={"frame": frame, "ts": record.ts + 10**9})
        for record, frame in ((other, 7), (release[2], 8))
    ]

    owners = _list_owners(_correlate(*release, *later))

    assert owners["3.0"] == "1"
    assert (owners["7.0"], owners["8.0"]) == (None, None)


def test_given_header_number_when_receiver_gave_it_then_same_ue() -> None:
    result = _correlate(
        build_message(
            1,
            "core.Open",
            ids=[
                _id("number", "42"),
                _id("session", "9", "192.0.2.1", "control"),
                _id("session", "8", "192.0.2.1", "user"),
            ],
        ),
        build_message(
            2, "core.Change", at=1, ids=[_id("header", "9", "192.0.2.1")]
        ),
        # The same number of another node, and of the user plane.
        build_message(
            3, "core.Change", at=2, ids=[_id("header", "9", "192.0.2.2")]
        ),
        build_message(
            4, "core.Change", at=3, ids=[_id("header", "8", "192.0.2.1")]
        ),
        # Nobody knows the node.
        build_message(5, "core.Change", at=4, ids=[_id("header", "9")]),
    )

    assert _list_owners(result) == {
        "1.0": "1",
        "2.0": "1",
        "3.0": "2",
        "4.0": "3",
        "5.0": None,
    }
    assert result.timeline[1].link == "addressed"
    assert result.quality.orphan_messages == 3


def test_given_one_side_of_a_rule_when_correlated_then_not_joined() -> None:
    tunnel = [_id("tunnel", "1", "192.0.2.1")]
    waiting = [
        build_message(1, "radio.Hello", ids=tunnel),
        build_message(2, "radio.Hello", at=1, ids=tunnel),
    ]
    other_side = build_message(
        3, "core.Open", at=2, ids=[_id("session", "1", "192.0.2.1", "user")]
    )

    alone, linked = _correlate(*waiting), _correlate(*waiting, other_side)

    # A number that a node uses for all UEs has only one side.
    assert _list_owners(alone) == {"1.0": "1", "2.0": "2"}
    assert set(_list_owners(linked).values()) == {"1"}
    assert linked.contexts[0].merged_from == ("2.0 tunnel 3.0",)


def test_given_message_about_many_ues_when_correlated_then_joins_none() -> None:
    links = [_id("link", value, "Office") for value in ("7", "8")]

    result = _correlate(
        build_message(1, "radio.Hello", ids=links[:1]),
        build_message(2, "radio.Hello", at=1, ids=links[1:]),
        build_message(3, "radio.Reset", at=2, ids=links, flags=["multi_ue"]),
    )

    assert _list_owners(result) == {"1.0": "1", "2.0": "2", "3.0": None}


def test_given_copy_of_a_message_when_correlated_then_not_in_result() -> None:
    first, *others = build_release()
    copy = first.model_copy(update={"frame": 9, "dup_of": first.key})

    assert _correlate(first, copy, *others) == _correlate(first, *others)


def test_given_identifier_without_rule_when_correlated_then_no_ue() -> None:
    result = _correlate(build_message(1, "core.Test", ids=[_id("color", "3")]))

    assert result.contexts == ()
    assert result.quality.orphan_messages == 1


def test_given_nested_identifier_without_rule_when_correlated_then_no_ue() -> (
    None
):
    result = _correlate(
        build_message(1, "core.Test"),
        build_message(
            1, "core.Inner", sub=1, parent_sub=0, ids=[_id("color", "3")]
        ),
    )

    assert _list_owners(result) == {"1.0": None, "1.1": None}
    assert result.quality.orphan_messages == 1


def test_given_subscribers_when_correlated_then_history_has_no_value() -> None:
    records = [
        build_message(1, "radio.Hello", ids=[_id("number", "99942")]),
        build_message(
            2,
            "core.Hello",
            at=1,
            ids=[_id("number", "99943"), _id("number", "99942")],
        ),
    ]

    result = _correlate(*records)

    history = [
        text
        for context in result.contexts
        for text in (*context.merged_from, *context.conflicts)
    ]
    assert history
    assert "999" not in "".join(history)


@pytest.mark.parametrize(
    "rules",
    [
        LinkRuleSet("1" * 12, ()),
        LinkRuleSet("1" * 12, (build_link_rules(), build_link_rules())),
        LinkRuleSet("1" * 12, (build_link_rules(strength="weak"),)),
        LinkRuleSet(
            "1" * 12,
            (
                LinkRules.model_validate_json(
                    json.dumps(
                        [
                            {
                                "rule": "ended",
                                "kind": "expire",
                                "on": "radio.Done",
                                "expire": ["link"],
                            }
                        ]
                    )
                ),
            ),
        ),
    ],
    ids=["none", "same_name", "weak", "no_link"],
)
def test_given_rule_of_later_release_when_checked_then_refused(
    rules: LinkRuleSet,
) -> None:
    with pytest.raises(InputDataError):
        rules.check()


def test_given_chain_of_permanent_rules_when_ends_meet_then_same_ue() -> None:
    # No message of the protocol in the middle is in the trace.
    middle = {"adapter": "core", "id": "number"}
    rules = [
        {
            "rule": name,
            "kind": "shared_value",
            "left": {"adapter": name, "id": "number"},
            "right": middle,
            "match": ["value"],
            "strength": "strong",
            "permanent": True,
        }
        for name in ("radio", "store")
    ]

    result = correlate_messages(
        [
            build_message(1, "radio.Hello", ids=[_id("number", "42")]),
            build_message(2, "store.Ask", at=1, ids=[_id("number", "42")]),
        ],
        LinkRuleSet(
            "1" * 12, (LinkRules.model_validate_json(json.dumps(rules)),)
        ),
        REVISION,
    )

    assert len(result.contexts) == 1
