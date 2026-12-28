from collections.abc import Sequence
from typing import Any

import pytest

from psim_core.binding.screen_binder import BoundStep, ScreenBinder
from psim_core.model import MessageRecord
from psim_core.test.signalling_samples import (
    RELEASE_STEPS,
    build_message,
    build_release,
    build_screen,
    build_step,
    build_topology,
)

ALL = {"Radio", "Core"}
ASK, REQUEST, RESPONSE, ORDER, DONE = build_release()


def _bind(
    records: Sequence[MessageRecord],
    signed: Sequence[MessageRecord] = (),
    steps: Sequence[Any] = (),
    interfaces: set[str] = ALL,
) -> list[BoundStep]:
    return ScreenBinder(
        build_screen(*steps),
        build_topology(),
        records,
        {record.key for record in signed},
        interfaces,
    ).bind()


def _describe(results: Sequence[BoundStep]) -> list[tuple[str, str | None]]:
    return [
        (item.method, " ".join(r.key for r in item.messages) or item.reason)
        for item in results
    ]


def test_given_signed_messages_when_bound_then_anchors() -> None:
    results = _bind(build_release(), build_release())

    assert _describe(results) == [
        ("anchor", "1.0"),
        ("anchor", "2.0"),
        ("anchor", "3.0"),
        ("anchor", "4.0"),
        ("none", "not_observable:Air"),
        ("anchor", "5.0"),
    ]
    assert {item.state for item in results} == {"BOUND", "NO_PACKET"}


def test_given_steps_between_anchors_when_bound_then_typed_and_first() -> None:
    again = REQUEST.model_copy(update={"frame": 30, "ts": REQUEST.ts + 1000})
    late = RESPONSE.model_copy(update={"frame": 31, "ts": DONE.ts + 10**9})

    results = _bind([*build_release(), again, late], signed=[ASK, ORDER, DONE])

    assert _describe(results)[1:3] == [
        ("typed_first", "2.0"),
        ("typed", "3.0"),
    ]
    assert [r.key for r in results[1].alternatives] == ["30.0"]
    assert results[1].confidence < results[2].confidence


def test_given_missing_messages_when_bound_then_reason_tells_why() -> None:
    radio = [ASK, ORDER]
    store = build_step(7, "gate", "store", {"msg_type": "core.Inner"})

    results = _bind(radio, radio, [*RELEASE_STEPS, store], {"Radio"})

    assert [item.reason for item in results] == [
        None,
        "interface_missing:Core",
        "interface_missing:Core",
        None,
        "not_observable:Air",
        "not_found",
        "same_node",
    ]


def test_given_multi_step_when_bound_then_all_messages() -> None:
    steps = [
        RELEASE_STEPS[0],
        build_step(
            2, "office", "gate", {"msg_type": "core.Request", "multi": True}
        ),
        RELEASE_STEPS[3],
    ]
    second = build_message(
        30, "core.Request", at=0.15, decode_quality="partial"
    )

    results = _bind([*build_release(), second], build_release(), steps)

    assert results[1].state == "BOUND_MULTI"
    assert results[1].decode_quality == "partial"
    # Only one of the two messages comes from the signature.
    assert _describe(results)[1] == ("typed", "2.0 30.0")


def test_given_other_order_when_signed_then_multi_step_is_bound() -> None:
    steps = [
        build_step(
            1, "office", "gate", {"msg_type": "core.Request", "multi": True}
        ),
        build_step(2, "station", "office", {"msg_type": "radio.Done"}),
    ]
    late = REQUEST.model_copy(update={"ts": DONE.ts + 10**9 // 2})

    assert _bind([DONE, late], [DONE, late], steps)[0].state == "BOUND"
    assert _bind([DONE, late], [DONE], steps)[0].reason == "not_found"


def test_given_other_values_when_bound_then_weak() -> None:
    match = {"msg_type": "radio.Ask", "where": {"cause": "other"}}
    steps = [build_step(1, "station", "office", match)]

    assert _describe(_bind([ASK], [ASK], steps)) == [("typed_weak", "1.0")]


@pytest.mark.parametrize(
    "changes",
    [
        {"src_node": "Office", "dst_node": "Station"},
        {"interface": "Other"},
        {"src_node": None},
    ],
)
def test_given_other_ends_when_bound_then_not_found(
    changes: dict[str, Any],
) -> None:
    record = build_message(1, "radio.Ask", **changes)

    (result,) = _bind([record], [record], RELEASE_STEPS[:1])

    assert result.reason == "not_found"


def test_given_two_stations_when_bound_then_lifeline_has_one_node() -> None:
    topology = build_topology()
    other = topology.nodes[0].model_copy(update={"name": "Station2"})
    topology = topology.model_copy(update={"nodes": (*topology.nodes, other)})
    stranger = DONE.model_copy(
        update={"frame": 6, "src_node": "Station2", "ts": DONE.ts - 5}
    )

    results = ScreenBinder(
        build_screen(RELEASE_STEPS[0], RELEASE_STEPS[5]),
        topology,
        [ASK, stranger, DONE],
        {ASK.key},
        ALL,
    ).bind()

    assert _describe(results) == [("anchor", "1.0"), ("typed", "5.0")]


def test_given_choice_and_middle_node_when_bound_then_both_hops() -> None:
    match = {
        "any": [{"msg_type": "core.Other"}, {"msg_type": "core.Request"}],
        "via": ["gate"],
        "multi": True,
    }
    # `via` belongs to the match as a whole.
    step = build_step(1, "office", "station", match, interface="Core")
    second = REQUEST.model_copy(
        update={"frame": 3, "src_node": "Gate", "dst_node": "Station"}
    )

    (result,) = _bind([REQUEST, second], (), [step])

    assert _describe([result]) == [("typed", "2.0 3.0")]


def test_given_ue_as_end_when_bound_then_its_name_is_its_type() -> None:
    record = build_message(1, "radio.Inner", src_node="phone")
    step = build_step(
        1, "phone", "office", {"msg_type": "radio.Inner"}, interface="Radio"
    )

    (result,) = _bind([record], (), [step])

    assert result.state == "BOUND"
