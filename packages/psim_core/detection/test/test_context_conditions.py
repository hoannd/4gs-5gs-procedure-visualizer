"""The words of table Z2-6: each has a run that fits and one that does not."""

from typing import Any

import pytest

from psim_core.detection.signature_matcher import Candidate, find_candidates
from psim_core.detection.ue_history import UEHistory
from psim_core.detection.variant_scores import score_variants
from psim_core.model import MessageRecord
from psim_core.model.signature import SimpleSignature
from psim_core.test.signalling_samples import (
    SECOND,
    START,
    build_message,
    build_signature,
)

# A family that opens a connection, and one that closes it.
CONNECT = build_signature(
    family="4g/connect",
    start={"any": [{"ref": "call", "msg_type": "radio.Call"}]},
    required=[],
    expected=[],
    end={"any": [{"ref": "answer", "msg_type": "radio.Answer"}]},
    exclude=[],
    ue_state_after=["connected", "registered"],
    variants=[{"variant": "4g/4a", "signature": "x"}],
)
CLOSE = CONNECT.model_copy(
    update={"family": "4g/close", "ue_state_after": ("idle",)}
)


def _build(**changes: Any) -> SimpleSignature:
    """Build a family from Ask to Done, without any other condition."""
    parts: dict[str, Any] = {
        "start": {"any": [_name("ask", "radio.Ask")]},
        "required": [],
        "expected": [],
        "end": {"any": [_name("done", "radio.Done")]},
        "exclude": [],
        "variants": [{"variant": "4g/3a", "signature": "x"}],
    }
    return build_signature(**(parts | changes))


def _name(ref: str, msg_type: str, **changes: Any) -> dict[str, Any]:
    return {"ref": ref, "msg_type": msg_type} | changes


def _build_messages(*messages: tuple[str, float]) -> list[MessageRecord]:
    return [
        build_message(frame, msg_type, at=at)
        for frame, (msg_type, at) in enumerate(messages, start=1)
    ]


def _find(
    signature: SimpleSignature,
    *messages: tuple[str, float],
    trace_end: float = 100,
) -> list[Candidate]:
    history = UEHistory(
        _build_messages(*messages),
        START,
        START + round(trace_end * SECOND),
    )
    return find_candidates([signature], history)


def _describe(candidate: Candidate) -> tuple[str, list[tuple[str, int]]]:
    return candidate.outcome, [(ref, r.frame) for ref, r in candidate.matches]


@pytest.mark.parametrize(
    ("times", "outcome"),
    [
        pytest.param([1, 2], "success::normal", id="two"),
        pytest.param([1], "incomplete::required-missing", id="one"),
    ],
)
def test_given_count_when_searched_then_each_message_needed(
    times: list[float], outcome: str
) -> None:
    signature = _build(
        required=[_name("order", "radio.Order", after="ask", count=2)]
    )

    (candidate,) = _find(
        signature,
        ("radio.Ask", 0),
        *(("radio.Order", at) for at in times),
        ("radio.Done", 3),
    )

    assert candidate.outcome == outcome
    assert ("order" in candidate.refs) == (len(times) == 2)


def test_given_count_when_answer_comes_after_first_then_it_joins() -> None:
    signature = _build(
        required=[
            _name("req", "core.Request", count=2),
            _name("rsp", "core.Response", after="req", count=2),
        ]
    )

    (candidate,) = _find(
        signature,
        ("radio.Ask", 0),
        ("core.Request", 1),
        ("core.Response", 2),
        ("core.Request", 3),
        ("core.Response", 4),
        ("radio.Done", 5),
    )

    assert candidate.outcome == "success::normal"


@pytest.mark.parametrize(
    ("before", "is_found"),
    [
        pytest.param([], True, id="unknown"),
        pytest.param(["radio.Shut"], True, id="idle"),
        pytest.param(["radio.Shut", "radio.Call"], False, id="connected"),
        pytest.param(["radio.Call", "radio.Shut"], True, id="idle_again"),
    ],
)
def test_given_ue_state_when_searched_then_only_other_state_refuses(
    before: list[str], *, is_found: bool
) -> None:
    signature = _build(
        start={"any": [_name("ask", "radio.Ask", ue_state="idle")]}
    )
    close = _build(
        family="4g/close",
        start={"any": [_name("shut", "radio.Shut")]},
        end={"any": [_name("shut", "radio.Shut")]},
        ue_state_after=["idle"],
        window="1s",
    )
    call = _build(
        family="4g/call",
        start={"any": [_name("call", "radio.Call")]},
        end={"any": [_name("call", "radio.Call")]},
        ue_state_after=["connected"],
    )
    messages = [(name, float(at)) for at, name in enumerate(before)]
    history = UEHistory(
        _build_messages(*messages, ("radio.Ask", 5), ("radio.Done", 6)),
        START,
        START,
    )

    found = find_candidates([signature, close, call], history)

    families = [item.signature.family for item in found]
    assert ("4g/release" in families) == is_found


@pytest.mark.parametrize(
    ("messages", "states"),
    [
        pytest.param(
            [("radio.Call", 0), ("radio.Answer", 1)],
            (False, True),
            id="after_the_end",
        ),
        pytest.param([("radio.Call", 0)], (None, None), id="not_finished"),
    ],
)
def test_given_procedure_when_it_ends_then_state_is_known(
    messages: list[tuple[str, float]], states: tuple[bool | None, bool | None]
) -> None:
    history = UEHistory(_build_messages(*messages), START, START)
    find_candidates([CONNECT], history)

    after = (START + 2 * SECOND, 1, 0)
    first = (START, 1, 0)

    assert history.test_state("idle", after) is states[0]
    assert history.test_state("registered", after) is states[1]
    assert history.test_state("registered", first) is None


@pytest.mark.parametrize(
    ("family", "score"), [(CLOSE, 1.0), (CONNECT, 0.0), (None, 0.5)]
)
def test_given_ue_state_test_when_scored_then_state_before_start_counts(
    family: SimpleSignature | None, score: float
) -> None:
    signature = _build(
        variants=[
            {
                "variant": "4g/3a",
                "signature": "x",
                "when": [
                    {"ue_state": "idle", "weight": 2},
                    {"present": "ask", "weight": 1},
                    {"absent": "ask", "weight": 1},
                ],
            }
        ]
    )
    history = UEHistory(
        _build_messages(
            ("radio.Call", 0),
            ("radio.Answer", 1),
            ("radio.Ask", 2),
            ("radio.Done", 3),
        ),
        START,
        START,
    )
    families = [signature] if family is None else [family, signature]
    candidate = find_candidates(families, history)[-1]

    ((_, value),) = score_variants(candidate, {"Radio"}, history)

    assert value == {1.0: 0.75, 0.0: 0.25, 0.5: 0.5}[score]


@pytest.mark.parametrize(
    ("neighbour", "at", "is_found"),
    [
        ({"msg_type": "radio.Call"}, 0, False),
        ({"msg_type": "radio.Call"}, -3, True),
        ({"msg_type": "radio.Other"}, 0, True),
        ({"protocol": "radio"}, 0, False),
        ({"protocol": "radio"}, -3, True),
        ({"protocol": "core"}, 0, True),
    ],
)
def test_given_without_prior_when_searched_then_neighbour_refuses(
    neighbour: dict[str, str], at: float, *, is_found: bool
) -> None:
    signature = _build(
        start={
            "any": [
                _name(
                    "ask",
                    "radio.Ask",
                    without_prior=neighbour | {"within": "2s"},
                )
            ]
        }
    )

    found = _find(
        signature, ("radio.Call", at), ("radio.Ask", 1), ("radio.Done", 2)
    )

    assert bool(found) == is_found


@pytest.mark.parametrize(
    ("at", "trace_end", "is_found"),
    [
        pytest.param(2, 100, False, id="soon"),
        pytest.param(9, 100, True, id="late"),
        pytest.param(9, 4, False, id="trace_too_short"),
    ],
)
def test_given_without_next_when_searched_then_neighbour_refuses(
    at: float, trace_end: float, *, is_found: bool
) -> None:
    neighbour = {"msg_type": "radio.Call", "within": "5s"}
    signature = _build(
        start={"any": [_name("ask", "radio.Ask", without_next=neighbour)]}
    )

    found = _find(
        signature,
        ("radio.Ask", 0),
        ("radio.Done", 1),
        ("radio.Call", at),
        trace_end=trace_end,
    )

    assert bool(found) == is_found


FALLBACK = _build(
    required=[_name("order", "radio.Order", after="ask")],
    expected=[_name("req", "core.Request")],
    end={
        "any": [
            _name("done", "radio.Done", after="order"),
            _name("order", "radio.Order", after="ask", fallback=True),
        ]
    },
)


@pytest.mark.parametrize(
    ("messages", "outcome", "refs"),
    [
        pytest.param(
            [("radio.Order", 1), ("core.Request", 2), ("radio.Done", 3)],
            "success::normal",
            ["ask", "order", "req", "done"],
            id="other_end",
        ),
        pytest.param(
            [("radio.Order", 1), ("core.Request", 2), ("radio.Test", 11)],
            "success::normal",
            ["ask", "order"],
            id="window",
        ),
        pytest.param(
            [("radio.Order", 1), ("core.Request", 2)],
            "success::normal",
            ["ask", "order"],
            id="trace_end",
        ),
        pytest.param(
            [("core.Request", 2), ("radio.Test", 11)],
            "incomplete::window",
            ["ask", "req"],
            id="no_fallback",
        ),
    ],
)
def test_given_fallback_when_no_other_end_then_it_ends(
    messages: list[tuple[str, float]], outcome: str, refs: list[str]
) -> None:
    (candidate,) = _find(FALLBACK, ("radio.Ask", 0), *messages)

    assert candidate.outcome == outcome
    assert [ref for ref, _ in candidate.matches] == refs


LAST = _build(
    start={"any": [_name("req", "core.Request")]},
    expected=[_name("other", "core.Other")],
    end={
        "any": [
            _name("done", "radio.Done"),
            _name("rsp", "core.Response", after="req", last=True),
        ]
    },
)


@pytest.mark.parametrize(
    ("messages", "matches", "outcome"),
    [
        pytest.param(
            [
                ("core.Response", 1),
                ("core.Request", 2),
                ("core.Response", 3),
                ("core.Other", 4),
            ],
            [("req", 1), ("rsp", 2), ("req", 3), ("rsp", 4)],
            "success::normal",
            id="two_sessions",
        ),
        pytest.param(
            [("core.Other", 1)],
            [("req", 1), ("other", 2)],
            "incomplete::trace-end",
            id="no_answer",
        ),
        pytest.param(
            [("core.Response", 1), ("radio.Done", 2), ("core.Response", 3)],
            [("req", 1), ("rsp", 2), ("done", 3)],
            "success::normal",
            id="other_end",
        ),
    ],
)
def test_given_last_when_messages_repeat_then_last_one_ends(
    messages: list[tuple[str, float]],
    matches: list[tuple[str, int]],
    outcome: str,
) -> None:
    (candidate,) = _find(LAST, ("core.Request", 0), *messages)

    assert _describe(candidate) == (outcome, matches)


def test_given_start_that_is_the_end_when_searched_then_no_window() -> None:
    report = _name("report", "radio.Report", where={"cause": "sleep"})
    signature = _build(start={"any": [report]}, end={"any": [report]})
    signature = signature.model_copy(update={"window": None})
    messages = [
        build_message(1, "radio.Report", cause="sleep"),
        build_message(2, "radio.Report", cause="wake", at=1),
        build_message(3, "radio.Report", cause="sleep", at=2),
    ]

    found = find_candidates([signature], UEHistory(messages, START, START))

    assert [_describe(item) for item in found] == [
        ("success::normal", [("report", 1)]),
        ("success::normal", [("report", 3)]),
    ]
