"""Free names stand for the protocols: only `content/` has the real ones."""

import pytest

from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.decoding.topology_analysis import TopologyAnalysis
from psim_core.model.topology_draft import (
    NodeSuggestion,
    TopologyDraft,
    TopologyDraftInputs,
)
from psim_core.model.trace_reports import Transport
from psim_core.test.catalog_samples import TRACE_ID
from psim_core.test.probe_samples import NODE_RULES, RULES, build_frame

A, B, C, D = (f"192.0.2.{number}" for number in range(1, 5))


def _send(source: str, destination: str, **fields: str) -> ProbeFrame:
    return build_frame(
        1,
        Endpoint(source, 5000),
        Endpoint(destination, 5000),
        transport=Transport.UDP,
        fields={n.replace("_", "."): value for n, value in fields.items()},
    )


def _open(source: str, destination: str) -> ProbeFrame:
    return build_frame(
        1,
        Endpoint(source, 5000),
        Endpoint(destination, 5000),
        transport=Transport.UDP,
        is_opening=True,
    )


def _draft(*frames: ProbeFrame) -> TopologyDraft:
    analysis = TopologyAnalysis(NODE_RULES, RULES)
    assert list(analysis.watch(frames)) == list(frames)
    return analysis.build_draft(
        TopologyDraftInputs.build(TRACE_ID, "0123456789ab", "0123456789ab")
    )


def _suggest(*frames: ProbeFrame) -> dict[str, str]:
    """Return the type of each node, or the state when it has no type."""
    return {
        node.address: node.type or f"?{node.state}"
        for node in _draft(*frames).nodes
    }


def _find(address: str, *frames: ProbeFrame) -> NodeSuggestion:
    (node,) = (n for n in _draft(*frames).nodes if n.address == address)
    return node


def test_given_opening_when_drafted_then_the_opener_is_the_client() -> None:
    # The first message goes the other way, and the ports are equal.
    frames = (_open(A, B), _send(B, A, radio_code="4"))

    assert _suggest(*frames) == {A: "mast", B: "core"}


def test_given_no_opening_when_drafted_then_nobody_guesses() -> None:
    node = _find(A, _send(A, B, radio_code="4"))

    assert (node.type, node.state) == (None, "uncertain")
    assert [hint.types for hint in node.hints] == [("mast", "core")]


def test_given_opening_of_other_connection_when_drafted_then_no_hint() -> None:
    frames = (_open(A, B), _send(A, C, web_type="1"))

    # Nothing says that A and B talk about signalling.
    assert _suggest(*frames) == {A: "?no_hint", C: "?no_hint"}


def test_given_requests_when_drafted_then_hint_has_count_and_reason() -> None:
    frame = _send(A, B, ask_app="7 7", ask_code="1 9")

    node = _find(B, frame, frame, _send(A, B, ask_app="7", ask_code="2"))

    (hint,) = node.hints
    assert (node.type, hint.observations) == ("store", 3)
    assert hint.reason == {"vi": "is asked", "en": "is asked"}


@pytest.mark.parametrize(
    "fields",
    [
        {"ask_app": "8", "ask_code": "1"},
        # The pattern fits a part of the value only.
        {"ask_app": "7", "ask_code": "12"},
        # One value is missing, so nobody knows which message has it.
        {"ask_app": "7", "ask_code": "1 2"},
        {"ask_app": "7"},
    ],
)
def test_given_other_values_when_drafted_then_rule_does_not_fit(
    fields: dict[str, str],
) -> None:
    assert _suggest(_send(A, B, web_type="1", **fields)) == {
        A: "?no_hint",
        B: "?no_hint",
    }


def test_given_chain_when_drafted_then_three_types() -> None:
    frames = (
        _send(A, B, tunnel_type="32"),
        _send(B, C, tunnel_type="32"),
        # The answer comes back, and a second node uses the same middle.
        _send(D, B, tunnel_type="32"),
    )

    assert _suggest(*frames, *_make_visible(A, B, C, D)) == {
        A: "core",
        B: "gate",
        C: "exit",
        D: "core",
    }


def test_given_request_without_next_hop_when_drafted_then_no_type() -> None:
    frames = (
        _send(B, C, tunnel_type="32"),
        # B gets its first request after it sent one, so the two do not fit.
        _send(A, B, tunnel_type="32"),
        *_make_visible(A, B, C),
    )

    assert set(_suggest(*frames).values()) == {"?no_hint"}


def test_given_relay_when_drafted_then_only_the_far_node_has_a_type() -> None:
    frames = (_send(A, B, web_path="/shop-x"), _send(B, C, web_path="/shop-x"))

    node = _find(B, *frames)

    assert (node.type, node.state) == (None, "relay")
    assert [hint.is_relayed for hint in node.hints] == [True]
    assert _find(C, *frames).type == "shop"


def test_given_relay_with_own_role_when_drafted_then_own_role_counts() -> None:
    frames = (
        _send(A, B, web_path="/shop-x"),
        _send(B, C, web_path="/shop-x"),
        _send(A, B, web_path="/bank-x"),
    )

    assert _find(B, *frames).type == "bank"


def test_given_two_functions_on_one_address_when_drafted_then_no_choice() -> (
    None
):
    node = _find(
        B,
        _send(A, B, web_path="/shop-x"),
        _send(A, B, web_path="/bank-x"),
    )

    assert (node.type, node.state) == (None, "several_types")
    assert [hint.types for hint in node.hints] == [("shop",), ("bank",)]


def test_given_typed_sender_when_session_then_receiver_follows() -> None:
    frames = (
        # The session comes before the messages that type its sender.
        _send(B, D, plane_type="50"),
        _send(A, B, tunnel_type="32"),
        _send(B, C, tunnel_type="32"),
    )

    assert _suggest(*frames) == {A: "core", B: "gate", C: "exit", D: "gate"}


def test_given_unknown_sender_when_session_then_the_network_decides() -> None:
    session = _send(A, B, plane_type="50")
    radio = _send(C, D, radio_code="4")
    tunnel = _send(C, D, tunnel_type="1")

    alone = _suggest(session)
    lone = _suggest(session, radio)
    mixed = _suggest(session, radio, tunnel)

    assert (alone[A], alone[B]) == ("?uncertain", "?uncertain")
    assert (lone[A], lone[B]) == ("shop", "worker")
    assert (mixed[A], mixed[B]) == ("?uncertain", "?uncertain")


def test_given_choice_against_the_type_when_drafted_then_several_types() -> (
    None
):
    frames = (
        _send(C, A, web_path="/bank-x"),
        _send(A, B, plane_type="50"),
    )

    # A bank sends no such session, so this address has a second function.
    assert _find(A, *frames).state == "several_types"


def test_given_traffic_without_signalling_when_drafted_then_not_listed() -> (
    None
):
    known = _send(A, B, other_field="1")
    unknown = build_frame(
        2,
        Endpoint(C, 1),
        Endpoint(D, 2),
        transport=Transport.UDP,
        is_decoded=False,
    )

    assert _suggest(known, unknown) == {C: "?no_hint", D: "?no_hint"}


def test_given_nodes_when_drafted_then_open_ones_first_in_order() -> None:
    frames = (
        _send("10.0.0.1", "10.0.0.2", web_path="/shop-x"),
        _send("2001:db8::1", "2001:db8::2", web_type="1"),
        _send("10.0.0.10", "10.0.0.9", web_type="1"),
        _send("10.0.0.1", "10.0.0.9", web_type="1"),
    )

    assert [node.address for node in _draft(*frames).nodes] == [
        "10.0.0.1",
        "10.0.0.9",
        "10.0.0.10",
        "2001:db8::1",
        "2001:db8::2",
        "10.0.0.2",
    ]


def _make_visible(*addresses: str) -> tuple[ProbeFrame, ...]:
    """Return signalling that no rule reads, between all addresses."""
    first, *others = addresses
    return tuple(_send(first, other, web_type="1") for other in others)
