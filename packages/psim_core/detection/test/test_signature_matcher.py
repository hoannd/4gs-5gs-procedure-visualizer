import json
from typing import Any

import pytest

from psim_core.detection.signature_matcher import Candidate, find_candidates
from psim_core.detection.signature_set import SignatureSet
from psim_core.detection.ue_history import UEHistory
from psim_core.detection.variant_scores import score_variants
from psim_core.model import MessageRecord
from psim_core.model.errors import InputDataError
from psim_core.model.signature import SignatureFile, SimpleSignature
from psim_core.test.signalling_samples import (
    RELEASE,
    build_message,
    build_release,
    build_signature,
)

SIGNATURE = build_signature()


def _find(
    signature: SimpleSignature, records: list[MessageRecord]
) -> list[Candidate]:
    return find_candidates([signature], _build_history(records))


def _build_history(records: list[MessageRecord]) -> UEHistory:
    return UEHistory(records, max(record.ts for record in records))


def _score(
    candidate: Candidate, interfaces: set[str]
) -> list[tuple[str, float]]:
    history = _build_history([record for _, record in candidate.matches])
    return [
        (variant.variant, score)
        for variant, score in score_variants(candidate, interfaces, history)
    ]


def test_given_normal_release_when_searched_then_one_success() -> None:
    (candidate,) = _find(SIGNATURE, build_release())

    assert candidate.outcome == "success::normal"
    assert [(ref, r.key) for ref, r in candidate.matches] == [
        ("ask", "1.0"),
        ("req", "2.0"),
        ("rsp", "3.0"),
        ("order", "4.0"),
        ("done", "5.0"),
    ]


@pytest.mark.parametrize(
    ("records", "outcomes"),
    [
        pytest.param(
            build_release()[:3], ["incomplete::trace-end"], id="trace_end"
        ),
        pytest.param(
            [*build_release()[:4], build_message(9, "core.Test", at=11)],
            ["incomplete::window"],
            id="window",
        ),
        pytest.param(
            [
                build_message(1, "radio.Ask"),
                build_message(2, "radio.Ask", at=1),
                build_message(3, "radio.Order", at=2),
                build_message(4, "radio.Done", at=3),
            ],
            ["incomplete::superseded", "success::normal"],
            id="new_start",
        ),
        pytest.param(
            [build_message(1, "radio.Goodbye"), *build_release()],
            [],
            id="larger_family_before",
        ),
        pytest.param(
            [build_message(1, "radio.Goodbye", at=-11), *build_release()],
            ["success::normal"],
            id="larger_family_long_before",
        ),
        pytest.param(
            [build_message(1, "radio.Done"), build_message(2, "core.Request")],
            [],
            id="no_start",
        ),
        pytest.param(
            [
                build_message(1, "radio.Ask"),
                build_message(2, "radio.Ask", at=1, retrans_of="1.0"),
            ],
            ["incomplete::trace-end"],
            id="same_message_again",
        ),
    ],
)
def test_given_messages_when_searched_then_outcomes(
    records: list[Any], outcomes: list[str]
) -> None:
    found = _find(SIGNATURE, records)

    assert [item.outcome for item in found] == outcomes


def test_given_missing_required_message_when_ended_then_incomplete() -> None:
    signature = build_signature(
        end={"any": [{"ref": "done", "msg_type": "radio.Done"}]}
    )
    records = [build_release()[0], build_release()[4]]

    (candidate,) = _find(signature, records)

    assert candidate.outcome == "incomplete::required-missing"


def test_given_second_session_when_searched_then_its_messages_join() -> None:
    release = build_release()
    more = release[1].model_copy(update={"frame": 20})

    (candidate,) = _find(SIGNATURE, [*release[:2], more, *release[2:]])

    assert [ref for ref, _ in candidate.matches].count("req") == 2


@pytest.mark.parametrize(
    ("records", "expected"),
    [
        (build_release(), [("4g/3a", 1.0), ("4g/3b", 0.0)]),
        (build_release()[3:], [("4g/3b", 1.0), ("4g/3a", 0.0)]),
        (
            [
                build_release()[0].model_copy(update={"cause": "other"}),
                *build_release()[1:],
            ],
            [("4g/3a", 0.6), ("4g/3b", 0.0)],
        ),
    ],
)
def test_given_release_when_scored_then_best_variant_first(
    records: list[Any], expected: list[tuple[str, float]]
) -> None:
    (candidate,) = _find(SIGNATURE, records)

    assert _score(candidate, {"Radio", "Core"}) == expected


def test_given_hidden_interface_when_scored_then_test_does_not_count() -> None:
    tests = [
        {"present": "req", "weight": 1},
        {
            "any": [{"present": "ask"}, {"absent": "req"}],
            "weight": 1,
        },
    ]
    signature = build_signature(
        variants=[{"variant": "4g/3a", "signature": "x", "when": tests}]
    )
    records = [r for r in build_release() if r.interface == "Radio"]
    (candidate,) = _find(signature, records)

    assert _score(candidate, {"Radio"})[0][1] == 1.0
    assert _score(candidate, {"Radio", "Core"})[0][1] == 0.5


_ASK = {"ref": "ask", "msg_type": "radio.Ask"}


@pytest.mark.parametrize(
    "changes",
    [
        {"window": None},
        {"variants": None},
        {"required": [{"ref": "x", "msg_type": "radio.X", "last": True}]},
        {"start": {"any": [_ASK | {"fallback": True}]}},
        {"exclude": [{"msg_type": "radio.X", "count": 2}]},
        {"exclude": [{"msg_type": "radio.X", "after": "ask"}]},
        {"ue_state_after": ["idle", "connected"]},
        {"required": [{"msg_type": "radio.Order"}]},
        {"required": [{"ref": "x", "msg_type": "radio.X", "after": "gone"}]},
        {
            "variants": [
                {
                    "variant": "4g/3a",
                    "signature": "x",
                    "when": [{"present": "gone", "weight": 1}],
                }
            ]
        },
        {
            "variants": [
                {
                    "variant": "4g/3a",
                    "signature": "x",
                    "when": [
                        {
                            "present": {
                                "msg_type": "radio.X",
                                "before": "2s",
                            },
                            "weight": 1,
                        }
                    ],
                }
            ]
        },
    ],
)
def test_given_part_of_later_release_when_listed_then_refused(
    changes: dict[str, Any],
) -> None:
    document = {
        name: value
        for name, value in (RELEASE | changes).items()
        if value is not None
    }
    signature = SignatureFile.model_validate_json(json.dumps(document)).root

    with pytest.raises(InputDataError, match="4g/release"):
        SignatureSet("2" * 12, (signature,)).check()


def test_given_no_signature_when_checked_then_refused() -> None:
    with pytest.raises(InputDataError):
        SignatureSet("2" * 12, ()).check()


def test_given_all_parts_when_checked_then_accepted() -> None:
    neighbour = {"protocol": "radio", "within": "1s"}
    signature = build_signature(
        required=[{"ref": "order", "msg_type": "radio.Order", "count": 2}],
        end={
            "any": [
                {"ref": "done", "msg_type": "radio.Done", "last": True},
                {"ref": "order", "msg_type": "radio.Order", "fallback": True},
            ]
        },
        exclude=[
            {"msg_type": "radio.X", "ue_state": "idle"}
            | {"without_prior": neighbour, "without_next": neighbour}
        ],
        ue_state_after=["idle", "registered"],
        variants=[
            {
                "variant": "4g/3a",
                "signature": "x",
                "when": [{"ue_state": "idle", "weight": 1}],
            }
        ],
    )

    SignatureSet("2" * 12, (signature,)).check()
