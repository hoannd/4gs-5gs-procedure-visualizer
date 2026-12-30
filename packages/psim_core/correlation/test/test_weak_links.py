import json
from typing import Any

import pytest

from psim_core.correlation.link_rule_set import LinkRuleSet
from psim_core.correlation.node_timelines import list_node_timelines
from psim_core.correlation.ue_correlation import (
    Correlation,
    correlate_messages,
)
from psim_core.model import LinkRules, MessageRecord
from psim_core.model.errors import InputDataError
from psim_core.test.signalling_samples import build_link_rules, build_message

SEARCH: dict[str, Any] = {
    "rule": "search",
    "kind": "adjacent",
    "adapters": ["core"],
    "on": "core.Search",
    "within": "1s",
    "strength": "weak",
}
RELEASED: dict[str, Any] = {
    "rule": "released",
    "kind": "expire",
    "on": ["radio.Done", "radio.Reset"],
    "expire": ["link"],
}
BACK = {
    "src_ip": "192.0.2.2",
    "dst_ip": "192.0.2.1",
    "src_port": 2000,
    "dst_port": 1000,
    "src_node": "Gate",
    "dst_node": "Office",
}


def _build_rules(*rules: dict[str, Any]) -> LinkRuleSet:
    return LinkRuleSet(
        "1" * 12,
        (
            build_link_rules(),
            LinkRules.model_validate_json(json.dumps(rules)),
        ),
    )


def _link(value: str) -> list[dict[str, str]]:
    return [{"kind": "link", "value": value, "scope": "Office"}]


def _correlate(*records: MessageRecord) -> Correlation:
    return correlate_messages(
        records, _build_rules(SEARCH, RELEASED), "cr-111111111111"
    )


def _list_links(result: Correlation) -> dict[str, tuple[Any, ...]]:
    return {
        item.message_key: (
            item.ue_id and item.ue_id.rpartition("-")[2],
            item.link,
            item.strength,
        )
        for item in result.timeline
    }


def _search(frame: int, at: float) -> list[MessageRecord]:
    return [
        build_message(frame, "core.Search", at=at, kind="request", txn="9"),
        build_message(
            frame + 1,
            "core.Search.response",
            at=at + 0.1,
            kind="response",
            txn="9",
            **BACK,
        ),
    ]


def test_given_search_after_message_of_ue_when_correlated_then_weak() -> None:
    result = _correlate(
        build_message(1, "radio.Ask", ids=_link("7")), *_search(2, at=0.5)
    )

    assert _list_links(result) == {
        "1.0": ("1", "same_message", "strong"),
        "2.0": ("1", "adjacent", "weak"),
        "3.0": ("1", "request_response", "weak"),
    }
    assert result.quality.model_dump() == {
        "contexts": 1,
        "orphan_messages": 1,
        "correlation_conflicts": 0,
        "node_messages": 0,
        "weak_links": 2,
    }


@pytest.mark.parametrize(
    ("ask", "at"),
    [
        ({"ids": _link("7")}, 1.5),
        # The node that searches had no part in the message.
        ({"ids": _link("7"), "dst_node": "Shop"}, 0.5),
        ({"ids": _link("7")}, -0.5),
        ({}, 0.5),
    ],
    ids=["late", "other_node", "before", "no_ue"],
)
def test_given_no_cause_when_searched_then_message_of_the_node(
    ask: dict[str, Any], at: float
) -> None:
    result = _correlate(
        build_message(1, "radio.Ask", **ask), *_search(2, at=at)
    )

    links = _list_links(result)
    assert links["2.0"] == links["3.0"] == (None, None, None)


def test_given_two_ues_when_searched_then_message_of_the_node() -> None:
    result = _correlate(
        build_message(1, "radio.Ask", ids=_link("7")),
        *_search(2, at=0.5),
        build_message(4, "radio.Ask", at=60, ids=_link("8")),
    )

    assert _list_links(result)["2.0"] == (None, None, None)
    assert result.quality.model_dump()["weak_links"] == 0


def test_given_other_message_when_near_ue_then_message_of_the_node() -> None:
    result = _correlate(
        build_message(1, "radio.Ask", ids=_link("7")),
        build_message(2, "core.Test", at=0.1),
    )

    assert _list_links(result)["2.0"] == (None, None, None)


def test_given_reset_of_many_when_numbers_come_back_then_other_ues() -> None:
    both = [*_link("7"), *_link("8")]

    result = _correlate(
        build_message(1, "radio.Ask", ids=_link("7")),
        build_message(2, "radio.Ask", at=1, ids=_link("8")),
        build_message(3, "radio.Reset", at=2, ids=both, flags=["multi_ue"]),
        build_message(4, "radio.Ask", at=3, ids=_link("7")),
        build_message(5, "radio.Ask", at=4, ids=_link("8")),
    )

    owners = {key: link[0] for key, link in _list_links(result).items()}
    assert owners == {
        "1.0": "1",
        "2.0": "2",
        "3.0": None,
        "4.0": "3",
        "5.0": "4",
    }
    assert result.contexts[0].merged_from == ()


def test_given_messages_without_ue_when_listed_then_by_both_nodes() -> None:
    records = [
        build_message(1, "radio.Ask", ids=_link("7")),
        build_message(2, "core.Test", at=5),
        build_message(3, "radio.Reset", at=6, flags=["multi_ue"]),
        build_message(4, "core.Test", at=7, src_node=None, dst_node=None),
    ]
    result = _correlate(*records)

    nodes = list_node_timelines(
        {record.key: record for record in records}, result.timeline
    )

    assert nodes == {
        "192.0.2.1": ("4.0",),
        "192.0.2.2": ("4.0",),
        "Gate": ("2.0",),
        "Office": ("2.0", "3.0"),
        "Station": ("3.0",),
    }
    assert result.quality.model_dump()["node_messages"] == 3


def test_given_time_rule_without_messages_when_checked_then_refused() -> None:
    rule = {name: value for name, value in SEARCH.items() if name != "on"}

    _build_rules(SEARCH).check()
    with pytest.raises(InputDataError):
        _build_rules(rule).check()
