"""Break one thing of the example at a time, and look for its rule."""

import copy
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from psim_core.authoring.content_issue import ContentRule, Severity
from psim_core.authoring.usecases.validate_content_use_case import (
    ContentReport,
    ValidateContentUseCase,
)
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_content_adapter import FakeContentAdapter
from psim_core.test.fake_content_sources_adapter import (
    FakeContentSourcesAdapter,
    load_example_content,
)
from psim_core.test.sad_contract import load_yaml_example

CORE = "scenario-packs/core"
VARIANT = f"{CORE}/4g/case-03/3a.yaml"
VERIFICATION = f"{CORE}/4g/case-03/verification.yaml"
LIFELINES = f"{CORE}/lifelines.yaml"
TOPOLOGY = f"{CORE}/story/topology-4g.yaml"
STORY = f"{CORE}/story/story.yaml"
STATES = f"{CORE}/story/states.yaml"
SIGNATURE = "signatures/4g/s1-release.yaml"
ENTRY = "spec-catalog/entries/s1ap.UEContextReleaseRequest.yaml"
SOURCES = "spec-catalog/sources.yaml"

type Files = dict[str, Any]
type Change = Callable[[Files], object]


def _validate(files: Files) -> ContentReport:
    builds = FakeContentAdapter(FakeArtifactsAdapter(Path()))
    sources = FakeContentSourcesAdapter(files)
    return ValidateContentUseCase(sources, builds).execute()


def _screen(files: Files) -> Any:
    return files[VARIANT]["screens"][0]


def _step(files: Files, number: int) -> Any:
    return _screen(files)["steps"][number - 1]


def _move(files: Files, old: str, new: str) -> None:
    files[new] = files.pop(old)


def _add_stage(files: Files, **stage: Any) -> None:
    files[STORY]["journey"].append(stage)


def _add_composite(files: Files, family: str) -> None:
    files["signatures/4g/pair.yaml"] = {
        "family": "4g/pair",
        "sequence": [
            {"ref": "one", "family": "4g/s1-release"},
            {"ref": "two", "family": family},
        ],
        "variants": [{"variant": "4g/5a", "signature": "4g/5a"}],
    }


def _add_timer(files: Files, **fields: Any) -> None:
    step = {
        "id": "s10",
        "kind": "timer",
        "at": "mme",
        "label": "Timer",
        "timer": "T1",
        "event": "start",
    }
    _screen(files)["steps"].append(step | fields)


def _add_timer_that_expires(files: Files) -> None:
    _add_timer(files)
    _add_timer(files, id="s11", event="expire")


def _add_failures(files: Files, msg_type: str) -> None:
    condition = {"any": [{"msg_type": msg_type}]}
    files["signatures/4g/s1-release.failures.yaml"] = {
        "family": "4g/s1-release",
        "failures": [
            {
                "id": "4g/s1-release/reject",
                "kind": "reject",
                "when": condition,
                "reason": "Bad",
            }
        ],
    }


def test_given_example_when_checked_then_only_counterpart_is_open() -> None:
    report = _validate(load_example_content())

    assert not report.has_errors
    assert [str(issue) for issue in report.issues] == [
        f"{VARIANT}:1: warning [reference-counterpart] "
        "the variant 5g/3a has no file yet"
    ]


def test_given_example_when_compared_with_sad_then_same_data() -> None:
    files = load_example_content()

    assert files[VARIANT] == load_yaml_example("D01", "variant")
    assert files[LIFELINES] == load_yaml_example("D01", "roles")
    assert files[STATES] == load_yaml_example("D02", "states")


@pytest.mark.parametrize(
    ("rule", "change"),
    [
        pytest.param(
            ContentRule.SCHEMA_CONTRACT,
            lambda files: _step(files, 2).pop("match"),
            id="observable-message-without-match",
        ),
        pytest.param(
            ContentRule.SCHEMA_CONTRACT,
            lambda files: _step(files, 2).update(optinal=True),
            id="step-with-unknown-field",
        ),
        pytest.param(
            ContentRule.REFERENCE_NAME,
            lambda files: _move(files, VARIANT, f"{CORE}/4g/case-04/3a.yaml"),
            id="variant-in-wrong-directory",
        ),
        pytest.param(
            ContentRule.REFERENCE_NAME,
            lambda files: files[TOPOLOGY].update(generation="5g"),
            id="topology-with-wrong-name",
        ),
        pytest.param(
            ContentRule.REFERENCE_NAME,
            lambda files: _move(
                files, ENTRY, "spec-catalog/entries/s1ap.Other.yaml"
            ),
            id="spec-entry-with-wrong-name",
        ),
        pytest.param(
            ContentRule.REFERENCE_NAME,
            lambda files: files.update(
                {"signatures/4g/copy.yaml": files[SIGNATURE]}
            ),
            id="family-in-two-files",
        ),
        pytest.param(
            ContentRule.REFERENCE_NAME,
            lambda files: files[VARIANT]["screens"].append(_screen(files)),
            id="two-screens-with-one-key",
        ),
        pytest.param(
            ContentRule.REFERENCE_NAME,
            lambda files: _step(files, 9).update(id="s1"),
            id="two-steps-with-one-id",
        ),
        pytest.param(
            ContentRule.REFERENCE_LIFELINE,
            lambda files: _screen(files)["lifelines"].append("amf"),
            id="unknown-lifeline-of-screen",
        ),
        pytest.param(
            ContentRule.REFERENCE_LIFELINE,
            lambda files: _screen(files)["lifelines"].append("ue"),
            id="lifeline-twice",
        ),
        pytest.param(
            ContentRule.REFERENCE_LIFELINE,
            lambda files: _screen(files)["lifelines"].remove("sgw"),
            id="step-uses-lifeline-that-screen-lacks",
        ),
        pytest.param(
            ContentRule.REFERENCE_LIFELINE,
            lambda files: files[LIFELINES]["groups"].pop("policy"),
            id="unknown-group",
        ),
        pytest.param(
            ContentRule.REFERENCE_LIFELINE,
            lambda files: files[LIFELINES]["roles"]["old_mme"].update(
                base="amf"
            ),
            id="unknown-base-of-role",
        ),
        pytest.param(
            ContentRule.REFERENCE_LIFELINE,
            lambda files: files[LIFELINES]["roles"].update(
                mme={"label": "MME", "base": "mme"}
            ),
            id="role-with-name-of-lifeline",
        ),
        pytest.param(
            ContentRule.REFERENCE_LIFELINE,
            lambda files: _step(files, 3)["match"].update(via=["amf"]),
            id="unknown-via",
        ),
        pytest.param(
            ContentRule.REFERENCE_MESSAGE_TYPE,
            lambda files: _step(files, 2)["match"].update(msg_type="s1ap.No"),
            id="unknown-message-type-of-step",
        ),
        pytest.param(
            ContentRule.REFERENCE_MESSAGE_TYPE,
            lambda files: files[SIGNATURE]["exclude"][0].update(
                msg_type="s1ap.No"
            ),
            id="unknown-message-type-of-signature",
        ),
        pytest.param(
            ContentRule.REFERENCE_MESSAGE_TYPE,
            lambda files: _add_failures(files, "s1ap.No"),
            id="unknown-message-type-of-failure",
        ),
        pytest.param(
            ContentRule.REFERENCE_SPEC,
            lambda files: files.pop(ENTRY),
            id="no-spec-entry",
        ),
        pytest.param(
            ContentRule.REFERENCE_SPEC,
            lambda files: _step(files, 2)["key_ies"][0].update(ie="Reason"),
            id="unknown-ie",
        ),
        pytest.param(
            ContentRule.REFERENCE_SPEC,
            lambda files: _step(files, 7).update(key_ies=[{"ie": "Cause"}]),
            id="key-ies-without-spec",
        ),
        pytest.param(
            ContentRule.REFERENCE_SPEC,
            lambda files: files[ENTRY]["source"].update(version="1.0.0"),
            id="spec-entry-of-other-version",
        ),
        pytest.param(
            ContentRule.REFERENCE_SIGNATURE,
            lambda files: files[VARIANT].update(signature="4g/other"),
            id="unknown-signature",
        ),
        pytest.param(
            ContentRule.REFERENCE_SIGNATURE,
            lambda files: _add_composite(files, "4g/tau"),
            id="unknown-family-of-composite",
        ),
        pytest.param(
            ContentRule.REFERENCE_COUNTERPART,
            lambda files: files[VARIANT].update(counterpart="4g/3b"),
            id="counterpart-in-same-generation",
        ),
        pytest.param(
            ContentRule.REFERENCE_COUNTERPART,
            lambda files: _step(files, 2).update(counterpart="4g/3a/main/s99"),
            id="unknown-counterpart-step",
        ),
        pytest.param(
            ContentRule.REFERENCE_SAME_AS,
            lambda files: _step(files, 2).update(same_as="s3"),
            id="same-as-is-not-a-full-id",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: files[TOPOLOGY]["nodes"][0].update(at=[12, 0]),
            id="node-outside-grid",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: files[TOPOLOGY]["areas"][0].update(
                cells=[3, 0, 3, 6]
            ),
            id="area-without-width",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: files[TOPOLOGY]["links"][0].update(to="enb2"),
            id="link-to-unknown-node",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: files[TOPOLOGY]["hotspots"][0].update(at="enb9"),
            id="hotspot-at-unknown-node",
        ),
        pytest.param(
            ContentRule.REFERENCE_STORY,
            lambda files: _add_stage(files, case=4, variants={"4g": ["4g/4a"]}),
            id="story-with-unknown-variant",
        ),
        pytest.param(
            ContentRule.REFERENCE_STORY,
            lambda files: _add_stage(files, case=4, variants={"4g": ["4g/3a"]}),
            id="story-with-variant-of-other-case",
        ),
        pytest.param(
            ContentRule.REFERENCE_STORY,
            lambda files: _add_stage(files, case=4, note="Again"),
            id="stage-repeats-case-that-was-not-shown",
        ),
        pytest.param(
            ContentRule.MEANING_INTERFACE,
            lambda files: _step(files, 3).update(interface="S1-MME"),
            id="interface-does-not-join-nodes",
        ),
        pytest.param(
            ContentRule.MEANING_INTERFACE,
            lambda files: _step(files, 3).update(interface="S99"),
            id="unknown-interface",
        ),
        pytest.param(
            ContentRule.MEANING_STATE,
            lambda files: _step(files, 9)["set"].pop("rrc"),
            id="steps-do-not-reach-after",
        ),
        pytest.param(
            ContentRule.MEANING_STATE,
            lambda files: files[STATES]["states"].update(
                again=files[STATES]["states"]["idle"]
            ),
            id="two-symbols-for-one-state",
        ),
        pytest.param(
            ContentRule.MEANING_STORY,
            lambda files: _add_stage(files, case=3, note="Again"),
            id="story-jumps-from-idle-to-connected",
        ),
        pytest.param(
            ContentRule.MEANING_TUNNEL,
            lambda files: _step(files, 5).update(event="established"),
            id="tunnel-does-not-reach-after",
        ),
        pytest.param(
            ContentRule.MEANING_PHASE,
            lambda files: _screen(files)["phases"][0].update(to="s99"),
            id="phase-with-unknown-step",
        ),
        pytest.param(
            ContentRule.MEANING_PHASE,
            lambda files: _screen(files)["phases"][1].update(to="s2"),
            id="phase-ends-before-start",
        ),
        pytest.param(
            ContentRule.MEANING_PHASE,
            lambda files: _screen(files)["phases"][0].update(to="s4"),
            id="phases-overlap",
        ),
        pytest.param(
            ContentRule.MEANING_TIMER, _add_timer, id="timer-without-end"
        ),
        pytest.param(
            ContentRule.MEANING_SIGNATURE,
            lambda files: _step(files, 6).update(optional=True),
            id="required-message-is-optional",
        ),
        pytest.param(
            ContentRule.MEANING_SIGNATURE,
            lambda files: _screen(files).update(
                steps=[
                    step
                    for step in _screen(files)["steps"]
                    if step["id"] != "s8"
                ]
            ),
            id="no-step-for-end-of-signature",
        ),
        pytest.param(
            ContentRule.MEANING_SAME_AS,
            lambda files: _step(files, 2).update(same_as="4g/3a/main/s3"),
            id="copy-differs",
        ),
        pytest.param(
            ContentRule.MEANING_VERIFICATION,
            lambda files: files[VERIFICATION][0].update(step="4g/3a/main/s77"),
            id="verification-of-unknown-step",
        ),
    ],
)
def test_given_one_fault_when_checked_then_its_rule_finds_it(
    rule: ContentRule, change: Change
) -> None:
    files = load_example_content()
    change(files)

    report = _validate(files)

    errors = {i.rule for i in report.issues if i.severity is Severity.ERROR}
    assert errors == {rule}


@pytest.mark.parametrize(
    ("rule", "change"),
    [
        pytest.param(
            ContentRule.SCHEMA_UNKNOWN_FILE,
            lambda files: files.update({"notes.yaml": {}}),
            id="file-without-contract",
        ),
        pytest.param(
            ContentRule.REFERENCE_SAME_AS,
            lambda files: _step(files, 2).update(same_as="4g/3b/main/s1"),
            id="copy-of-variant-without-file",
        ),
        pytest.param(
            ContentRule.MEANING_VERIFICATION,
            lambda files: _step(files, 3)["spec_ref"].update(step=9),
            id="step-changed-after-verification",
        ),
        pytest.param(
            ContentRule.MEANING_VERIFICATION,
            lambda files: files[SOURCES]["sources"][0].update(version="19.3.0"),
            id="new-version-of-spec",
        ),
    ],
)
def test_given_open_work_when_checked_then_only_warning(
    rule: ContentRule, change: Change
) -> None:
    files = load_example_content()
    change(files)

    report = _validate(files)

    assert not report.has_errors
    assert rule in {issue.rule for issue in report.issues}


@pytest.mark.parametrize(
    "change",
    [
        pytest.param(
            lambda files: _add_timer(files, carries_over=True),
            id="timer-that-carries-over",
        ),
        pytest.param(
            _add_timer_that_expires,
            id="timer-that-expires",
        ),
        pytest.param(
            lambda files: _step(files, 7).update(same_as="4g/3a/main/s7"),
            id="equal-copy",
        ),
        pytest.param(
            lambda files: _add_failures(files, "s1ap.*"),
            id="failure-for-each-message-of-protocol",
        ),
        pytest.param(
            lambda files: _add_composite(files, "4g/s1-release"),
            id="composite-of-known-families",
        ),
    ],
)
def test_given_allowed_change_when_checked_then_no_error(
    change: Change,
) -> None:
    files = load_example_content()
    change(files)

    assert not _validate(files).has_errors


def test_given_one_bad_step_when_checked_then_one_finding() -> None:
    files = load_example_content()
    del _step(files, 7)["interface"]

    (issue,) = _validate(files).issues

    assert "steps.6.message.interface" in issue.message


def test_given_variant_without_screens_when_checked_then_finding() -> None:
    files = load_example_content()
    files[VARIANT]["screens"] = []

    assert _validate(files).has_errors


def test_given_no_lifelines_file_when_checked_then_error_not_crash() -> None:
    files = load_example_content()
    del files[LIFELINES]

    assert _validate(files).has_errors


def test_given_no_files_when_checked_then_nothing_found() -> None:
    assert _validate({}).issues == ()


def _add_generated(files: Files) -> Any:
    """Add a generated entry for each message of the adapter.

    Return the IEs of the one that is the same as the written one.
    """
    written = files[ENTRY]
    adapter = files[f"adapters/{written['protocol']}.yaml"]
    for item in adapter["message"]["types"].values():
        entry = copy.deepcopy(written) | {"spec_key": item["type"]}
        files[_get_generated_path(item["type"])] = entry
    return files[_get_generated_path(written["spec_key"])]["ies"]


def _get_generated_path(spec_key: str) -> str:
    return f"spec-catalog/generated/{spec_key}.yaml"


def test_given_generated_entry_with_more_when_checked_then_no_error() -> None:
    files = load_example_content()
    ies = _add_generated(files)
    ies[0]["attrs"]["contains"] = "Part"
    ies.append({"id": "New", "name": "New", "presence": "O"})

    report = _validate(files)

    assert not report.has_errors
    key = files[ENTRY]["spec_key"]
    entry = report.content.map_spec_entries()[key]
    assert "New" not in entry.list_ie_names()


@pytest.mark.parametrize(
    ("kind", "written", "generated", "is_error"),
    [
        ("openapi", "C", "O", False),
        ("openapi", "C", "M", True),
        ("openapi", "M", "O", True),
        ("openapi", "O", "C", True),
        ("asn1", "C", "O", True),
    ],
)
def test_given_condition_when_checked_then_only_openapi_may_say_optional(
    kind: str,
    written: str,
    generated: str,
    is_error: bool,  # noqa: FBT001
) -> None:
    files = load_example_content()
    _add_generated(files)[0]["presence"] = generated
    path = ENTRY.replace("/entries/", "/generated/")
    files[path]["source"]["kind"] = kind
    files[ENTRY]["ies"][0]["presence"] = written

    assert _validate(files).has_errors is is_error


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda ies: ies.pop(0), "has no IE"),
        (lambda ies: ies[0].update(presence="O"), "presence of"),
        (lambda ies: ies[0].update(type="Other"), "type of"),
        (lambda ies: ies[0]["attrs"].update(ie_id=99), "attrs of"),
        (lambda ies: ies[0].pop("attrs"), "attrs of MME-UE-S1AP-ID"),
    ],
)
def test_given_other_generated_entry_when_checked_then_error(
    change: Callable[[Any], object], message: str
) -> None:
    files = load_example_content()
    change(_add_generated(files))

    issues = [
        issue
        for issue in _validate(files).issues
        if issue.severity is Severity.ERROR
    ]

    assert [issue.rule for issue in issues] == [ContentRule.MEANING_SPEC]
    assert message in issues[0].message


def test_given_message_without_entry_when_checked_then_error() -> None:
    files = load_example_content()
    _add_generated(files)
    del files[_get_generated_path("s1ap.HandoverNotify")]

    (issue,) = [
        issue
        for issue in _validate(files).issues
        if issue.severity is Severity.ERROR
    ]

    assert issue.rule is ContentRule.MEANING_SPEC
    assert issue.message == "s1ap.HandoverNotify has no Spec Entry"


def test_given_entry_for_each_direction_when_checked_then_no_error() -> None:
    files = load_example_content()
    _add_generated(files)
    name = "s1ap.HandoverNotify"
    entry = files.pop(_get_generated_path(name))
    for key in (f"{name}.Uplink", f"{name}.Downlink"):
        files[_get_generated_path(key)] = entry | {"spec_key": key}

    assert not _validate(files).has_errors
