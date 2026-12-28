import json
from typing import Any

import pytest

from psim_core.detection.signature_matcher import find_candidates
from psim_core.detection.signature_set import SignatureSet
from psim_core.detection.variant_scores import score_variants
from psim_core.model.errors import InputDataError
from psim_core.model.signature import SignatureFile
from psim_core.test.signalling_samples import (
    RELEASE,
    build_message,
    build_release,
    build_signature,
)

SIGNATURE = build_signature()


def test_given_normal_release_when_searched_then_one_success() -> None:
    (candidate,) = find_candidates(SIGNATURE, build_release())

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
    found = find_candidates(SIGNATURE, records)

    assert [item.outcome for item in found] == outcomes


def test_given_missing_required_message_when_ended_then_incomplete() -> None:
    signature = build_signature(
        end={"any": [{"ref": "done", "msg_type": "radio.Done"}]}
    )
    records = [build_release()[0], build_release()[4]]

    (candidate,) = find_candidates(signature, records)

    assert candidate.outcome == "incomplete::required-missing"


def test_given_second_session_when_searched_then_its_messages_join() -> None:
    release = build_release()
    more = release[1].model_copy(update={"frame": 20})

    (candidate,) = find_candidates(
        SIGNATURE, [*release[:2], more, *release[2:]]
    )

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
    (candidate,) = find_candidates(SIGNATURE, records)

    scores = score_variants(candidate, {"Radio", "Core"})

    assert [(v.variant, score) for v, score in scores] == expected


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
    (candidate,) = find_candidates(signature, records)

    assert score_variants(candidate, {"Radio"})[0][1] == 1.0
    assert score_variants(candidate, {"Radio", "Core"})[0][1] == 0.5


_ASK = {"ref": "ask", "msg_type": "radio.Ask"}


@pytest.mark.parametrize(
    "changes",
    [
        {"window": None},
        {"variants": None},
        {"start": {"any": [_ASK | {"count": 2}]}},
        {"start": {"any": [_ASK | {"fallback": True}]}},
        {"start": {"any": [_ASK | {"ue_state": "idle"}]}},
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
        SignatureSet("2" * 12, (signature,)).list_simple()


def test_given_no_or_composite_signature_when_listed_then_refused() -> None:
    composite = SignatureFile.model_validate_json(
        json.dumps(
            {
                "family": "4g/both",
                "sequence": [
                    {"ref": "a", "family": "4g/release"},
                    {"ref": "b", "family": "4g/release"},
                ],
                "variants": [{"variant": "4g/5a", "signature": "x"}],
            }
        )
    ).root

    for signatures in ((), (composite,)):
        with pytest.raises(InputDataError):
            SignatureSet("2" * 12, signatures).list_simple()
