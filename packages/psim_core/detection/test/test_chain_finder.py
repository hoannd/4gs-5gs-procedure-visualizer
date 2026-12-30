from typing import Any

import pytest

from psim_core.detection.chain_finder import Chain, find_chains
from psim_core.detection.signature_matcher import find_candidates
from psim_core.detection.signature_set import SignatureSet
from psim_core.detection.ue_history import UEHistory
from psim_core.model import MessageRecord
from psim_core.model.errors import InputDataError
from psim_core.model.signature import (
    CompositeSignature,
    SimpleSignature,
)
from psim_core.test.signalling_samples import (
    START,
    build_chain,
    build_message,
    build_signature,
)


def _build_family(name: str, *starts: str, **changes: Any) -> SimpleSignature:
    """Build a family of two messages, such as `radio.Ask` to `radio.AskEnd`."""
    title = name.title()
    return build_signature(
        **{
            "family": f"4g/{name}",
            "start": {
                "any": [
                    {"ref": item.lower(), "msg_type": f"radio.{item}"}
                    for item in starts or (title,)
                ]
            },
            "required": [],
            "expected": [],
            "end": {"any": [{"ref": "end", "msg_type": f"radio.{title}End"}]},
            "exclude": [],
            "variants": [{"variant": "4g/3a", "signature": "x"}],
        }
        | changes
    )


UPDATE = _build_family("update")
RELEASE = _build_family("release", "Release", "Quiet", ue_state_after=["idle"])
MOVE = _build_family("move", ue_state_after=["connected"])
FAMILIES = (UPDATE, RELEASE, MOVE)
SEQUENCE: list[dict[str, Any]] = [
    {"ref": "upd", "family": "4g/update", "where": {"cause": "timer"}},
    {"ref": "rel", "family": "4g/release", "within": "5s"},
]


def _run(
    frame: int, name: str, at: float, cause: str = "timer", end: str = ""
) -> list[MessageRecord]:
    """Build one run of a family. It takes one second."""
    return [
        build_message(frame, f"radio.{name}", at=at, cause=cause),
        build_message(frame + 1, f"radio.{end or name}End", at=at + 1),
    ]


def _find(
    records: list[MessageRecord], *signatures: CompositeSignature
) -> list[Chain]:
    history = UEHistory(records, START, START)
    return find_chains(signatures, find_candidates(FAMILIES, history), history)


def _list_frames(chains: list[Chain]) -> list[list[int]]:
    return [[part.start.frame for part in chain.parts] for chain in chains]


@pytest.mark.parametrize(
    ("records", "frames"),
    [
        pytest.param(
            [*_run(1, "Update", 0), *_run(3, "Release", 2)],
            [[1, 3]],
            id="one_after_the_other",
        ),
        pytest.param(
            [*_run(1, "Update", 0), *_run(3, "Release", 7)],
            [],
            id="too_late",
        ),
        pytest.param(
            [*_run(1, "Release", 0), *_run(3, "Update", 2)],
            [],
            id="wrong_order",
        ),
        pytest.param(
            [*_run(1, "Update", 0, cause="move"), *_run(3, "Release", 2)],
            [],
            id="other_value",
        ),
        pytest.param([*_run(1, "Update", 0)], [], id="one_part"),
        pytest.param(
            [
                *_run(1, "Update", 0),
                *_run(3, "Release", 2),
                *_run(5, "Release", 4),
            ],
            [[1, 3]],
            id="one_update_for_two_releases",
        ),
        pytest.param(
            [
                build_message(1, "radio.Update", cause="timer"),
                *_run(2, "Update", 0.5),
                *_run(4, "Release", 2),
            ],
            [[2, 4]],
            id="repeated_start",
        ),
        pytest.param(
            [
                *_run(1, "Update", 0),
                *_run(3, "Update", 1.5, cause="move"),
                *_run(5, "Release", 3),
            ],
            [],
            id="nearest_run_has_other_value",
        ),
        pytest.param(
            [
                *_run(1, "Update", 0),
                *_run(3, "Release", 2),
                *_run(5, "Update", 50),
                *_run(7, "Release", 52),
            ],
            [[1, 3], [5, 7]],
            id="two_times",
        ),
    ],
)
def test_given_runs_when_searched_then_chains(
    records: list[MessageRecord], frames: list[list[int]]
) -> None:
    assert _list_frames(_find(records, build_chain(SEQUENCE))) == frames


@pytest.mark.parametrize(("name", "count"), [("Quiet", 1), ("Release", 0)])
def test_given_start_ref_when_searched_then_only_this_start(
    name: str, count: int
) -> None:
    chain = build_chain([SEQUENCE[0], SEQUENCE[1] | {"start_ref": "quiet"}])
    records = [*_run(1, "Update", 0), *_run(3, name, 2, end="Release")]

    assert len(_find(records, chain)) == count


@pytest.mark.parametrize(
    ("before", "count"), [("Release", 1), ("Move", 0), (None, 1)]
)
def test_given_ue_state_when_searched_then_only_other_state_refuses(
    before: str | None, count: int
) -> None:
    chain = build_chain([SEQUENCE[0] | {"ue_state": "idle"}, SEQUENCE[1]])
    records = [*_run(3, "Update", 10), *_run(5, "Release", 12)]
    if before is not None:
        records = [*_run(1, before, 0), *records]

    assert len(_find(records, chain)) == count


def test_given_two_chains_when_they_share_run_then_first_start_gets_it() -> (
    None
):
    moved = build_chain(
        [
            {"ref": "move", "family": "4g/move"},
            {"ref": "upd", "family": "4g/update", "within": "5s"},
        ],
        family="4g/moved",
    )
    records = [
        *_run(1, "Move", 0),
        *_run(3, "Update", 2),
        *_run(5, "Release", 4),
    ]

    found = _find(records, build_chain(SEQUENCE), moved)

    assert [item.signature.family for item in found] == ["4g/moved"]


def test_given_chain_of_known_families_when_checked_then_accepted() -> None:
    chain = build_chain([SEQUENCE[0], SEQUENCE[1] | {"start_ref": "quiet"}])

    SignatureSet("2" * 12, (*FAMILIES, chain)).check()


@pytest.mark.parametrize(
    "chain",
    [
        build_chain([SEQUENCE[0], {"ref": "rel", "family": "4g/release"}]),
        build_chain([SEQUENCE[0] | {"within": "1s"}, SEQUENCE[1]]),
        build_chain([SEQUENCE[0], SEQUENCE[1] | {"ref": "upd"}]),
        build_chain([SEQUENCE[0], SEQUENCE[1] | {"family": "4g/gone"}]),
        build_chain([SEQUENCE[0], SEQUENCE[1] | {"family": "4g/both"}]),
        build_chain([SEQUENCE[0], SEQUENCE[1] | {"start_ref": "gone"}]),
        build_chain(SEQUENCE, window="5s"),
        build_chain(
            SEQUENCE,
            variants=[
                {
                    "variant": "4g/5a",
                    "signature": "x",
                    "when": [{"present": "upd", "weight": 1}],
                }
            ],
        ),
    ],
)
def test_given_chain_that_cannot_run_when_checked_then_refused(
    chain: CompositeSignature,
) -> None:
    with pytest.raises(InputDataError, match="4g/both"):
        SignatureSet("2" * 12, (*FAMILIES, chain)).check()
