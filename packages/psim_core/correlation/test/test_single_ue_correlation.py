import pytest

from psim_core.correlation.link_rule_set import LinkRuleSet
from psim_core.correlation.single_ue_correlation import correlate_single_ue
from psim_core.model.errors import InputDataError
from psim_core.test.signalling_samples import (
    build_link_rules,
    build_message,
    build_release,
)

REVISION = "cr-111111111111"
RULES = LinkRuleSet("1" * 12, (build_link_rules(),))


def _name(value: str) -> list[dict[str, str]]:
    return [{"kind": "number", "value": value}]


def test_given_one_ue_when_correlated_then_answer_and_nested_belong() -> None:
    nested = build_message(4, "radio.Inner", at=0.3, sub=1, parent_sub=0)
    alone = build_message(9, "core.Test", at=0.35, kind="request", txn="6")
    subscriber = build_message(6, "radio.Hello", at=1, ids=_name("42"))
    records = [*build_release(), nested, alone, subscriber]

    result = correlate_single_ue(records, RULES, REVISION)

    links = {item.message_key: item for item in result.timeline}
    assert {key: item.link for key, item in links.items()} == {
        "1.0": "same_message",
        "2.0": "same_message",
        "3.0": "request_response",
        "4.0": "same_message",
        "4.1": "same_message",
        "5.0": "same_message",
        "6.0": "same_message",
        "9.0": None,
    }
    assert links["9.0"].ue_id is None
    (context,) = result.contexts
    assert context.ue_id == "ue-111111111111-1"
    assert context.interfaces == {"Core": 2, "Radio": 5}
    link, number = context.identifiers
    assert (link.evidence_key, number.evidence_key) == ("1.0", "6.0")
    assert (link.valid_from, link.valid_to) == (records[0].ts, records[4].ts)
    assert result.quality.model_dump() == {
        "contexts": 1,
        "orphan_messages": 0,
        "correlation_conflicts": 0,
    }


def test_given_reused_number_when_answered_then_last_request_counts() -> None:
    release = build_release()
    other = release[1].model_copy(update={"frame": 7, "ids": ()})
    # The number 5 comes back later, for a message of no UE.
    later = [
        record.model_copy(update={"frame": frame, "ts": record.ts + 10, **ids})
        for record, frame, ids in (
            (other, 7, {}),
            (release[2], 8, {}),
        )
    ]
    later = [r.model_copy(update={"ts": r.ts + 10**9}) for r in later]

    result = correlate_single_ue([*release, *later], RULES, REVISION)

    owners = {item.message_key: item.ue_id for item in result.timeline}
    assert owners["3.0"] is not None
    assert (owners["7.0"], owners["8.0"]) == (None, None)


def test_given_no_subscriber_when_correlated_then_messages_are_orphans() -> (
    None
):
    result = correlate_single_ue(build_release(), RULES, REVISION)

    assert result.quality.orphan_messages == 4


def test_given_two_subscribers_when_correlated_then_refused_without_value() -> (
    None
):
    records = [
        build_message(1, "radio.Hello", ids=_name("42")),
        build_message(2, "core.Hello", ids=_name("43")),
    ]

    with pytest.raises(InputDataError, match="2 subscribers") as caught:
        correlate_single_ue(records, RULES, REVISION)

    assert "42" not in str(caught.value)


def test_given_no_message_with_identifier_when_correlated_then_no_ue() -> None:
    result = correlate_single_ue(
        [build_message(1, "core.Test")], RULES, REVISION
    )

    assert result.contexts == ()


@pytest.mark.parametrize(
    "rules",
    [
        LinkRuleSet("1" * 12, ()),
        LinkRuleSet("1" * 12, (build_link_rules(match=["value", "scope"]),)),
        LinkRuleSet(
            "1" * 12,
            (
                build_link_rules(
                    kind="same_message", adapters=["radio"], ids=["number"]
                ),
            ),
        ),
    ],
)
def test_given_rule_of_later_release_when_checked_then_refused(
    rules: LinkRuleSet,
) -> None:
    with pytest.raises(InputDataError):
        rules.check()
