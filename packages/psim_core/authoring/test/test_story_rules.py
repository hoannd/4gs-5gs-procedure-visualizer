"""Follow the journey of D.2.4 with the states of table D2-2."""

import json
from pathlib import PurePosixPath
from typing import Any

import pytest

from psim_core.authoring.content_set import ContentFile, ContentSet
from psim_core.authoring.source_document import SourceDocument
from psim_core.authoring.story_rules import (
    list_state_change_issues,
    list_story_plan_issues,
    list_story_reference_issues,
    list_story_state_issues,
)
from psim_core.model.content_files import StatesFile, StoryFile
from psim_core.model.scenario import ScenarioVariant
from psim_core.test.fake_content_sources_adapter import load_example_content
from psim_core.test.sad_contract import load_yaml_example

STATES = {
    "4g": {
        "off": {"emm": "EMM-DEREGISTERED"},
        "connected": {
            "emm": "EMM-REGISTERED",
            "ecm": "ECM-CONNECTED",
            "rrc": "RRC-CONNECTED",
        },
        "idle": {
            "emm": "EMM-REGISTERED",
            "ecm": "ECM-IDLE",
            "rrc": "RRC-IDLE",
        },
    },
    "5g": {
        "off": {"rm": "RM-DEREGISTERED"},
        "connected": {
            "rm": "RM-REGISTERED",
            "cm": "CM-CONNECTED",
            "rrc": "RRC_CONNECTED",
        },
        "idle": {"rm": "RM-REGISTERED", "cm": "CM-IDLE", "rrc": "RRC_IDLE"},
        "inactive": {
            "rm": "RM-REGISTERED",
            "cm": "CM-CONNECTED",
            "rrc": "RRC_INACTIVE",
        },
    },
}
# State before and after the variant `a` of each case (D.3 and D.4).
CASES = {
    1: ("off", "connected"),
    2: ("connected", "off"),
    3: ("connected", "idle"),
    4: ("idle", "connected"),
    5: ("idle", "idle"),
    6: ("connected", "connected"),
    7: ("idle", "idle"),
    8: ("connected", "connected"),
    9: ("idle", "idle"),
    10: ("connected", "off"),
    11: ("off", "connected"),
}


def _make_file[M: (StoryFile, StatesFile, ScenarioVariant)](
    model: type[M], name: str, value: Any
) -> ContentFile[M]:
    document = SourceDocument(PurePosixPath(name), value)
    return ContentFile(document, model.model_validate_json(json.dumps(value)))


def _make_content(journey: list[Any]) -> ContentSet:
    """Return variants that have only the states of the UE."""
    example = load_example_content()["scenario-packs/core/4g/case-03/3a.yaml"]
    states = {
        f"{generation}/{case}a": (names[before], names[after])
        for generation, names in STATES.items()
        for case, (before, after) in CASES.items()
    }
    connected = STATES["5g"]["connected"]
    states["5g/1b"] = (connected, connected)
    variants = [
        _make_file(
            ScenarioVariant,
            f"{name}.yaml",
            example | {"variant": name, "before": before, "after": after},
        )
        for name, (before, after) in states.items()
    ]
    story = load_yaml_example("D02", "journey") | {"journey": journey}
    return ContentSet([_make_file(StoryFile, "story.yaml", story), *variants])


def _load_journey() -> list[Any]:
    journey: list[Any] = load_yaml_example("D02", "journey")["journey"]
    return journey


def test_given_journey_of_sad_when_followed_then_no_jump() -> None:
    content = _make_content(_load_journey())

    assert list(list_story_reference_issues(content)) == []
    assert list(list_story_state_issues(content)) == []


def test_given_journey_of_sad_when_read_then_all_cases_in_order() -> None:
    first = dict.fromkeys(stage["case"] for stage in _load_journey())

    assert list(first) == list(CASES)


@pytest.mark.parametrize(
    "index",
    [
        pytest.param(index, id=f"stage-{index}")
        for index, stage in enumerate(_load_journey())
        if "variants" not in stage
    ],
)
def test_given_no_joining_stage_when_followed_then_jump_in_both(
    index: int,
) -> None:
    journey = _load_journey()
    del journey[index]

    issues = list(list_story_state_issues(_make_content(journey)))

    assert [issue.message.split()[4][:2] for issue in issues] == ["4g", "5g"]


def test_given_stage_of_one_generation_when_followed_then_other_skips() -> None:
    journey = [
        {"case": 1, "variants": {"4g": ["4g/1a"], "5g": ["5g/1a"]}},
        {"case": 3, "variants": {"4g": ["4g/3a"]}},
        {"case": 5, "variants": {"4g": ["4g/5a"], "5g": ["5g/5a"]}},
    ]

    (issue,) = list_story_state_issues(_make_content(journey))

    assert issue.message == (
        "the story jumps between 5g/1a and 5g/5a: "
        "cm from CM-CONNECTED to CM-IDLE, "
        "rrc from RRC_CONNECTED to RRC_IDLE"
    )


@pytest.mark.parametrize(
    ("variants", "want"),
    [
        pytest.param(
            {"4g": ["5g/1a"]}, "5g/1a is not a variant of 4g", id="generation"
        ),
        pytest.param(
            {"4g": ["4g/11a"]},
            "the first variant of case 1 is 4g/11a",
            id="case",
        ),
    ],
)
def test_given_wrong_variant_in_stage_when_checked_then_error(
    variants: Any, want: str
) -> None:
    content = _make_content([{"case": 1, "variants": variants}])

    issues = list(list_story_reference_issues(content))

    assert want in [issue.message for issue in issues]


def _list_state_changes(
    name: str, before: str, after: str, exceptions: list[Any]
) -> list[str]:
    """Check one variant against the graph of figures D2-3 and D2-5."""
    example = load_example_content()["scenario-packs/core/4g/case-03/3a.yaml"]
    states = STATES[name[:2]]
    variant = example | {
        "variant": name,
        "before": states[before],
        "after": states[after],
    }
    story = load_yaml_example("D02", "journey") | {"exceptions": exceptions}
    content = ContentSet(
        [
            _make_file(ScenarioVariant, "variant.yaml", variant),
            _make_file(StoryFile, "story.yaml", story),
            _make_file(
                StatesFile, "states.yaml", load_yaml_example("D02", "states")
            ),
        ]
    )
    return [issue.message for issue in list_state_change_issues(content)]


@pytest.mark.parametrize("generation", STATES)
@pytest.mark.parametrize("case", CASES)
def test_given_variant_of_case_when_checked_then_edge_of_graph(
    generation: str, case: int
) -> None:
    before, after = CASES[case]

    assert _list_state_changes(f"{generation}/{case}a", before, after, []) == []


@pytest.mark.parametrize(
    ("name", "before", "after"),
    [
        pytest.param("5g/3c", "connected", "inactive", id="suspend"),
        pytest.param("5g/4c", "inactive", "connected", id="resume"),
        pytest.param("5g/7b", "inactive", "inactive", id="area-update"),
    ],
)
def test_given_inactive_variant_when_checked_then_edge_of_graph(
    name: str, before: str, after: str
) -> None:
    assert _list_state_changes(name, before, after, []) == []


def test_given_change_of_other_case_when_checked_then_error() -> None:
    assert _list_state_changes("4g/3a", "connected", "connected", []) == [
        "case 3 does not go from connected to connected: correct the states, "
        "or give a reason in the exceptions of the story"
    ]


def test_given_exception_when_checked_then_no_error() -> None:
    exceptions = [{"variant": "5g/1b", "reason": "Second part of case 1"}]

    assert _list_state_changes("5g/1b", "connected", "connected", []) != []
    assert (
        _list_state_changes("5g/1b", "connected", "connected", exceptions) == []
    )


def _list_plan_issues(**changes: Any) -> list[str]:
    story = load_yaml_example("D02", "journey") | changes
    states = load_yaml_example("D02", "states")
    content = ContentSet(
        [
            *_make_content(_load_journey()).list_files(ScenarioVariant),
            _make_file(StoryFile, "story.yaml", story),
            _make_file(StatesFile, "states.yaml", states),
        ]
    )
    return [issue.message for issue in list_story_plan_issues(content)]


def test_given_plan_and_branch_when_checked_then_no_error() -> None:
    branch = {"state": "inactive", "title": "T", "text": "T"}

    assert (
        _list_plan_issues(
            planned=[{"variant": "5g/3c", "title": "Suspend"}],
            branches=[branch | {"variants": ["5g/3c", "5g/3a"]}],
        )
        == []
    )


def test_given_plan_with_a_file_when_checked_then_error() -> None:
    line = {"variant": "4g/3b", "title": "Release"}

    assert _list_plan_issues(
        planned=[{"variant": "4g/3a", "title": "Release"}, line, line]
    ) == [
        "4g/3a is not a plan any more, or is here twice: remove this line",
        "4g/3b is not a plan any more, or is here twice: remove this line",
    ]


def test_given_branch_without_its_parts_when_checked_then_error() -> None:
    branch = {"state": "asleep", "title": "T", "text": "T"}

    assert _list_plan_issues(branches=[branch | {"variants": ["5g/3c"]}]) == [
        "no state asleep in states.yaml",
        "no variant 5g/3c, and no plan for it",
    ]
