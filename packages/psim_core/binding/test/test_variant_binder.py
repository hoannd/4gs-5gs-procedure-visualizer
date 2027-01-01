from collections.abc import Sequence
from typing import Any

import pytest

from psim_core.binding.bound_step import BoundStep
from psim_core.binding.hidden_traffic import HiddenTraffic, find_hidden_traffic
from psim_core.binding.variant_binder import TraceEvidence, VariantBinder
from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.evidence_pack import HiddenConnection
from psim_core.test.signalling_samples import (
    RELEASE_STEPS,
    SECOND,
    START,
    build_connection,
    build_message,
    build_release,
    build_screen,
    build_step,
    build_topology,
)

ALL = {"Radio", "Core"}
ASK, REQUEST, RESPONSE, ORDER, DONE = build_release()


def _bind(  # noqa: PLR0913 - each has a normal value
    records: Sequence[MessageRecord],
    signed: Sequence[MessageRecord] = (),
    steps: Sequence[Any] = (),
    interfaces: set[str] = ALL,
    *,
    more_steps: Sequence[Any] = (),
    topology: TopologyMap | None = None,
    traffic: Sequence[HiddenTraffic] = (),
) -> list[BoundStep]:
    """Bind one screen, or two when there are more steps."""
    screens = [build_screen(*steps)]
    if more_steps:
        screens.append(
            build_screen(*more_steps).model_copy(update={"key": "more"})
        )
    return VariantBinder(
        screens,
        TraceEvidence(
            topology or build_topology(),
            records,
            {record.key for record in signed},
            interfaces,
            traffic,
        ),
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


def _add_station() -> TopologyMap:
    topology = build_topology()
    other = topology.nodes[0].model_copy(update={"name": "Station2"})
    return topology.model_copy(update={"nodes": (*topology.nodes, other)})


def test_given_two_stations_when_bound_then_lifeline_has_one_node() -> None:
    stranger = DONE.model_copy(
        update={"frame": 6, "src_node": "Station2", "ts": DONE.ts - 5}
    )

    results = _bind(
        [ASK, stranger, DONE],
        [ASK],
        [RELEASE_STEPS[0], RELEASE_STEPS[5]],
        topology=_add_station(),
    )

    assert _describe(results) == [("anchor", "1.0"), ("typed", "5.0")]


def test_given_other_node_for_a_role_when_bound_then_conflict() -> None:
    moved = DONE.model_copy(update={"src_node": "Station2"})
    steps = [RELEASE_STEPS[0], RELEASE_STEPS[5]]

    _, result = _bind(
        [ASK, moved], [ASK, moved], steps, topology=_add_station()
    )
    # After the last signed message, another procedure can use the node.
    _, later = _bind([ASK, moved], [ASK], steps, topology=_add_station())

    assert (result.state, result.reason) == (
        "NO_PACKET",
        "role_conflict:station",
    )
    assert result.alternatives == (moved,)
    assert later.reason == "not_found"


def _split_gate() -> TopologyMap:
    topology = build_topology()
    other = topology.nodes[2].model_copy(update={"name": "GateData"})
    return topology.model_copy(update={"nodes": (*topology.nodes, other)})


@pytest.mark.parametrize(
    ("interface", "expected"),
    [
        # The new node has an interface of its own: it is the other plane.
        ("Data", ("anchor", "9.0")),
        # Both nodes do the same work, so they are two functions.
        ("Core", ("none", "role_conflict:gate")),
    ],
)
def test_given_function_on_two_nodes_when_bound_then_lifeline_has_both(
    interface: str, expected: tuple[str, str]
) -> None:
    marker = build_message(
        9,
        "data.End",
        src_node="GateData",
        dst_node="Station",
        interface=interface,
    ).model_copy(update={"ts": RESPONSE.ts + 1})
    # The two planes talk with each other too.
    order = build_message(
        10,
        "inner.Order",
        src_node="Gate",
        dst_node="GateData",
        interface="Inner",
    )
    step = build_step(
        9, "gate", "station", {"msg_type": "data.End"}, interface=interface
    )
    signed = [REQUEST, RESPONSE, marker]

    results = _bind(
        [*signed, order],
        signed,
        [*RELEASE_STEPS[1:3], step],
        topology=_split_gate(),
    )

    assert _describe(results)[2] == expected


def test_given_optional_step_with_same_message_when_bound_then_last() -> None:
    match = {"msg_type": "core.Request", "multi": True}
    steps = [
        build_step(1, "office", "gate", match, optional=True),
        build_step(2, "office", "gate", match),
    ]

    results = _bind([REQUEST], [REQUEST], steps)

    assert _describe(results) == [("none", "not_found"), ("anchor", "2.0")]


def test_given_two_screens_when_bound_then_roles_and_messages_are_shared() -> (
    None
):
    stranger = DONE.model_copy(
        update={"frame": 6, "src_node": "Station2", "ts": DONE.ts - 5}
    )
    again = ASK.model_copy(update={"frame": 7, "ts": ASK.ts + SECOND // 4})

    results = _bind(
        [ASK, again, stranger, DONE],
        [ASK],
        [RELEASE_STEPS[0]],
        more_steps=[RELEASE_STEPS[0], RELEASE_STEPS[5]],
        topology=_add_station(),
    )

    assert [(item.screen, *_describe([item])[0]) for item in results] == [
        ("main", "anchor", "1.0"),
        ("more", "typed", "7.0"),
        ("more", "typed", "5.0"),
    ]


def test_given_two_screens_when_bound_then_only_one_interface_has_order() -> (
    None
):
    # The network sends the request of the second screen first.
    early = REQUEST.model_copy(update={"ts": ASK.ts - SECOND // 2})
    steps = [RELEASE_STEPS[0]], [RELEASE_STEPS[1]]
    (screen, more) = steps

    apart = _bind([early, ASK], [early], screen, more_steps=more)
    together = _bind([early, ASK], [early], [*screen, *more])

    assert apart[0].state == "BOUND"
    assert together[0].reason == "not_found"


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


# A phone that speaks to the office through the station, as NAS does.
UP = build_step(
    2, "phone", "office", {"msg_type": "inner.Up"}, interface="Inner"
)
DOWN = build_step(
    3, "office", "phone", {"msg_type": "inner.Down"}, interface="Inner"
)
FIRST, LAST = RELEASE_STEPS[0], RELEASE_STEPS[5]


def _hide(
    frame: int, at: float, msg_type: str = "inner.hidden", **changes: Any
) -> MessageRecord:
    ends = {"src_node": "phone", "dst_node": "Office", "interface": "Inner"}
    return build_message(
        frame,
        msg_type,
        at=at,
        **ends
        | {
            "cipher_state": "ciphered",
            "cipher_reason": "nas_no_key",
            "decode_quality": "partial",
        }
        | changes,
    )


HIDDEN_UP = _hide(12, 0.1)
HIDDEN_DOWN = _hide(13, 0.2, src_node="Office", dst_node="phone")


def _bind_hidden(
    *hidden: MessageRecord, steps: Sequence[Any] = (FIRST, UP, DOWN, LAST)
) -> list[BoundStep]:
    return _bind([ASK, *hidden, DONE], [ASK, DONE], steps)


def test_given_as_many_ciphered_as_steps_when_bound_then_positional() -> None:
    results = _bind_hidden(HIDDEN_UP, HIDDEN_DOWN)

    assert _describe(results)[1:3] == [
        ("positional", "12.0"),
        ("positional", "13.0"),
    ]
    assert {
        (item.state, item.reason, item.confidence) for item in results[1:3]
    } == {("CIPHERED", "nas_no_key", 0.4)}


@pytest.mark.parametrize(
    "hidden",
    [
        # One message for two steps, and three messages for two steps.
        [HIDDEN_UP],
        [HIDDEN_UP, _hide(14, 0.15), HIDDEN_DOWN],
        # The number fits, but the directions do not.
        [HIDDEN_UP, _hide(14, 0.15)],
    ],
)
def test_given_other_number_or_way_when_bound_then_no_step_is_assigned(
    hidden: list[MessageRecord],
) -> None:
    results = _bind_hidden(*hidden)

    assert {item.state for item in results[1:3]} == {"NO_PACKET"}
    assert results[1].reason == "ciphered_not_assigned"
    # The reviewer sees the messages that can be the right one.
    assert HIDDEN_UP in results[1].alternatives


def test_given_ciphered_outside_the_gap_when_bound_then_not_counted() -> None:
    before = _hide(10, -0.1)
    after = _hide(20, 0.6)
    readable = _hide(11, 0.05, msg_type="inner.Other", cipher_state="plain")
    part = _hide(11, 0.05, sub=1, parent_sub=0)

    results = _bind_hidden(
        before, readable, part, HIDDEN_UP, HIDDEN_DOWN, after
    )

    assert [item.method for item in results[1:3]] == ["positional"] * 2


def test_given_no_bound_step_after_when_bound_then_not_assigned() -> None:
    results = _bind_hidden(HIDDEN_UP, steps=(FIRST, UP))

    assert results[1].reason == "ciphered_not_assigned"


def test_given_next_screen_when_bound_then_its_result_closes_the_gap() -> None:
    # The first screen has no step after `UP`. The ciphered message of the
    # second screen is clear, and it ends the time of the first one.
    order, late = RELEASE_STEPS[3], _hide(15, 0.35)
    records = [ASK, HIDDEN_UP, ORDER, late, DONE]

    results = _bind(
        records,
        [ASK, ORDER, DONE],
        [FIRST, UP],
        more_steps=[order, UP | {"id": "s9"}, LAST],
    )

    assert _describe(results) == [
        ("anchor", "1.0"),
        ("positional", "12.0"),
        ("anchor", "4.0"),
        ("positional", "15.0"),
        ("anchor", "5.0"),
    ]


def test_given_message_in_two_gaps_when_bound_then_nobody_gets_it() -> None:
    # The ciphered message is in the frame of the order, and a diagram can
    # draw it before or after the order.
    inside = _hide(
        4, 0.3, sub=1, parent_sub=0, src_node="Office", dst_node="phone"
    )
    steps = [FIRST, DOWN, RELEASE_STEPS[3], DOWN | {"id": "s9"}, LAST]

    results = _bind([ASK, ORDER, inside, DONE], [ASK, ORDER, DONE], steps)

    assert [results[n].reason for n in (1, 3)] == ["ciphered_not_assigned"] * 2


def test_given_two_capture_points_when_bound_then_clock_can_differ() -> None:
    early = _hide(12, -0.005, capture_point=1)

    (_, result, _) = _bind_hidden(early, steps=(FIRST, UP, LAST))
    (_, same_clock, _) = _bind_hidden(
        _hide(12, -0.005), steps=(FIRST, UP, LAST)
    )

    assert result.state == "CIPHERED"
    assert same_clock.state == "NO_PACKET"


@pytest.mark.parametrize("ends", [("Office", "Gate"), ("Gate", "Office")])
def test_given_unread_traffic_when_bound_then_window(
    ends: tuple[str, str],
) -> None:
    traffic = _hide_traffic("Core", *ends)

    results = _bind([ASK, DONE], [ASK, DONE], traffic=[traffic])

    assert _describe(results)[1:3] == [("window", "tls_no_secret")] * 2
    assert results[1].state == "CIPHERED"
    assert (results[1].messages, results[1].decode_quality) == ((), None)
    # A message that a person can read is always better.
    assert _bind(build_release(), traffic=[traffic])[1].state == "BOUND"


def test_given_traffic_of_others_when_bound_then_no_window() -> None:
    traffic = [
        _hide_traffic("Other", "Office", "Gate"),
        _hide_traffic("Core", "Station", "Gate"),
    ]

    results = _bind([ASK, DONE], [ASK, DONE], traffic=traffic)

    assert results[1].state == "NO_PACKET"


@pytest.mark.parametrize(
    ("changes", "count"),
    [
        ({}, 1),
        ({"client": "198.51.100.1:40000"}, 0),
        ({"state": "decrypted", "reason": None}, 0),
        ({"activity": None}, 0),
        (
            {
                "activity": [
                    {"first_ts": 1, "last_ts": START - 1, "frames": 1},
                    {
                        "first_ts": START + SECOND + 1,
                        "last_ts": START + 2 * SECOND,
                        "frames": 1,
                    },
                ]
            },
            0,
        ),
    ],
)
def test_given_connection_when_searched_then_unread_data_in_the_time(
    changes: dict[str, Any], count: int
) -> None:
    connection = build_connection().model_copy(
        update={
            name: value
            for name, value in changes.items()
            if name != "activity" or value is None
        }
    )
    if changes.get("activity"):
        connection = build_connection(**changes)

    found = list(
        find_hidden_traffic(
            [connection], build_topology(), START, START + SECOND
        )
    )

    assert found == [_hide_traffic("Core", "Office", "Gate")] * count


def test_given_two_active_times_when_searched_then_only_those_count() -> None:
    times = [
        (START - 5 * SECOND, 1, 10),
        (START, 2, 200),
        (START + SECOND, 3, 3000),
    ]
    connection = build_connection(
        sni="gate.test",
        version="New",
        activity=[
            {
                "first_ts": first,
                "last_ts": first + 1,
                "frames": 1,
                "records": records,
                "size": size,
            }
            for first, records, size in times
        ],
    )

    (found,) = find_hidden_traffic(
        [connection], build_topology(), START, START + SECOND
    )

    assert found.connection == HiddenConnection(
        client="Office",
        server="Gate",
        server_name="gate.test",
        version="New",
        records=5,
        size=3200,
    )


def test_given_two_connections_when_bound_then_step_has_both() -> None:
    traffic = [
        _hide_traffic("Core", "Office", "Gate"),
        _hide_traffic("Core", "Station", "Gate"),
        _hide_traffic("Core", "Gate", "Office"),
    ]

    results = _bind([ASK, DONE], [ASK, DONE], traffic=traffic)

    assert [item.client for item in results[1].connections] == [
        "Office",
        "Gate",
    ]


def _hide_traffic(interface: str, client: str, server: str) -> HiddenTraffic:
    return HiddenTraffic(
        interface,
        HiddenConnection(client=client, server=server),
        "tls_no_secret",
    )


def _delay_answer(seconds: float) -> MessageRecord:
    """Return the answer as a busy node sends it: after the next message."""
    return RESPONSE.model_copy(
        update={"frame": 20, "ts": ORDER.ts + round(seconds * SECOND)}
    )


@pytest.mark.parametrize("signed", [(), (ORDER,), (ASK, ORDER, DONE)])
def test_given_late_answer_when_bound_then_its_request_finds_it(
    signed: Sequence[MessageRecord],
) -> None:
    late = _delay_answer(0.05)

    results = _bind([ASK, REQUEST, ORDER, late, DONE], signed)

    # The order of the drawing still finds the message before the answer.
    assert [item.messages for item in results] == [
        (ASK,),
        (REQUEST,),
        (late,),
        (ORDER,),
        (),
        (DONE,),
    ]
    assert results[2].method == "typed"


def test_given_late_answer_of_another_request_when_bound_then_not_found() -> (
    None
):
    other = _delay_answer(0.05).model_copy(update={"txn": "6"})

    results = _bind([ASK, REQUEST, ORDER, other, DONE], [ASK, ORDER, DONE])

    assert results[2].reason == "not_found"


def test_given_two_answers_when_bound_then_each_has_its_request() -> None:
    steps = [
        *RELEASE_STEPS[:4],
        build_step(7, "office", "gate", {"msg_type": "core.Request"}),
        build_step(8, "gate", "office", {"msg_type": "core.Response"}),
    ]
    request = REQUEST.model_copy(update={"frame": 6, "ts": DONE.ts, "txn": "6"})
    second = RESPONSE.model_copy(
        update={"frame": 7, "ts": DONE.ts + SECOND // 10, "txn": "6"}
    )
    first = RESPONSE.model_copy(
        update={"frame": 8, "ts": DONE.ts + SECOND // 5}
    )

    results = _bind([ASK, REQUEST, ORDER, request, second, first], (), steps)

    assert [item.messages for item in results] == [
        (ASK,),
        (REQUEST,),
        (first,),
        (ORDER,),
        (request,),
        (second,),
    ]


def test_given_late_answer_when_bound_then_ciphered_gap_stays_open() -> None:
    steps = [
        *RELEASE_STEPS[:3],
        build_step(
            7, "office", "phone", {"msg_type": "x.Y"}, interface="Inner"
        ),
        LAST,
    ]
    late = RESPONSE.model_copy(
        update={"frame": 20, "ts": DONE.ts + SECOND // 10}
    )

    results = _bind([ASK, REQUEST, HIDDEN_DOWN, DONE, late], (), steps)

    assert results[2].messages == (late,)
    assert _describe(results)[3] == ("positional", "13.0")


def test_given_same_answer_twice_in_drawing_when_late_then_first_step() -> None:
    answer = {"msg_type": "core.Response"}
    steps = [
        *RELEASE_STEPS[:2],
        build_step(3, "gate", "office", answer, optional=True),
        RELEASE_STEPS[3],
        build_step(7, "gate", "office", answer),
        RELEASE_STEPS[5],
    ]
    late = _delay_answer(1)

    results = _bind([ASK, REQUEST, ORDER, DONE, late], [DONE], steps)

    assert results[2].messages == (late,)
    assert results[4].reason == "not_found"
