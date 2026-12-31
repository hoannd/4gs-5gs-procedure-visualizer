"""Break one thing of the example at a time, and look for its rule."""

import copy
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from psim_core.authoring.content_issue import (
    ContentIssue,
    ContentRule,
    Severity,
)
from psim_core.authoring.usecases.validate_content_use_case import (
    ContentReport,
    ValidateContentUseCase,
)
from psim_core.model.spec_entry import SpecEntry
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_content_adapter import FakeContentAdapter
from psim_core.test.fake_content_sources_adapter import (
    FakeContentSourcesAdapter,
    load_example_content,
)
from psim_core.test.privacy_samples import PRIVACY_DOCUMENT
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
KEY = "s1ap.UEContextReleaseRequest"
OVERRIDES = "spec-catalog/overrides"
OVERRIDE = f"{OVERRIDES}/{KEY}.yaml"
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


def _remove_signature(files: Files, *, observable: bool) -> None:
    """Remove the signature, and say if the trace still shows a step."""
    del files[VARIANT]["signature"]
    del files["signatures/4g/s1-release.yaml"]
    if observable:
        return
    for step in _screen(files)["steps"]:
        if step["kind"] == "message":
            step["observable"] = False
            step.pop("match", None)


def _add_stage(files: Files, **stage: Any) -> None:
    files[STORY]["journey"].append(stage)
    if stage["case"] != files[TOPOLOGY]["hotspots"][0]["case"]:
        _add_to_map(files, "hotspots", case=stage["case"], at="enb1", label="A")


def _add_to_map(files: Files, name: str, **item: Any) -> None:
    files[TOPOLOGY].setdefault(name, []).append(item)


def _add_link(files: Files, **fields: Any) -> None:
    link = {"from": "enb1", "to": "mme1", "interface": "S1-MME"}
    _add_to_map(files, "links", **link | fields)


def _add_bus(files: Files, **fields: Any) -> None:
    bus = {
        "interface": "S1-MME",
        "row": 2,
        "cols": [0, 5],
        "nodes": ["enb1", "mme1"],
    }
    _add_to_map(files, "buses", **bus | fields)


def _start_elsewhere(files: Files) -> None:
    node = files[TOPOLOGY]["nodes"][0]
    files[TOPOLOGY]["nodes"].append(node | {"key": "enb2", "at": [2, 4]})
    files[TOPOLOGY]["ue"]["start"]["at"] = "enb2"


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


def _add_nas_step_with_two_stations(files: Files) -> None:
    files[LIFELINES]["passes"] = {"NAS": ["enb"]}
    files["adapters/interfaces.yaml"]["interfaces"].append(
        {"interface": "NAS", "between": [["ue", "mme"]]}
    )
    _screen(files)["lifelines"].append("target_enb")
    _screen(files)["steps"].append(
        {
            "id": "s10",
            "kind": "message",
            "from": "ue",
            "to": "mme",
            "interface": "NAS",
            "label": "Test",
            "observable": False,
            "spec_ref": {"doc": "TS 23.401", "clause": "5.3.5"},
        }
    )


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


def test_given_two_stations_when_step_names_one_then_no_error() -> None:
    files = load_example_content()
    _add_nas_step_with_two_stations(files)
    _step(files, 10)["through"] = "target_enb"

    assert not _validate(files).has_errors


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
            lambda files: _remove_signature(files, observable=True),
            id="observable-step-without-signature",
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
            ContentRule.REFERENCE_MAP,
            lambda files: _add_link(files, via=[[12, 0]]),
            id="link-turns-outside-grid",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: _add_link(files, hidden=True),
            id="hidden-link-that-no-variant-shows",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: _add_link(files, only_for=["5g/6b"]),
            id="link-for-variant-of-other-generation",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: _add_bus(files, cols=[5, 0]),
            id="bus-from-right-to-left",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: _add_bus(files, cols=[0, 3]),
            id="bus-does-not-reach-node",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: _add_bus(files, nodes=["enb1", "enb9"]),
            id="bus-to-unknown-node",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: files[TOPOLOGY]["hotspots"].clear(),
            id="case-without-hotspot",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: files[TOPOLOGY]["hotspots"].append(
                files[TOPOLOGY]["hotspots"][0]
            ),
            id="case-with-two-hotspots",
        ),
        pytest.param(
            ContentRule.REFERENCE_MAP,
            lambda files: files[TOPOLOGY]["hotspots"][0].update(
                tai_list=["ta9"]
            ),
            id="case-gives-unknown-area",
        ),
        pytest.param(
            ContentRule.MEANING_INTERFACE,
            lambda files: _add_link(files, interface="S11"),
            id="link-does-not-join-nodes",
        ),
        pytest.param(
            ContentRule.MEANING_INTERFACE,
            lambda files: _add_bus(files, interface="S11"),
            id="bus-does-not-join-nodes",
        ),
        pytest.param(
            ContentRule.MEANING_STORY,
            _start_elsewhere,
            id="ue-is-not-where-case-starts",
        ),
        pytest.param(
            ContentRule.MEANING_STORY,
            lambda files: files[TOPOLOGY]["hotspots"][0].update(
                tai_list=["city1"]
            ),
            id="ue-is-outside-its-areas",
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
            ContentRule.REFERENCE_LIFELINE,
            lambda files: files[LIFELINES].update(passes={"NAS": ["gnb"]}),
            id="passed-node-type-without-lifeline",
        ),
        pytest.param(
            ContentRule.MEANING_INTERFACE,
            lambda files: _step(files, 3).update(through="enb"),
            id="message-does-not-go-through-node",
        ),
        pytest.param(
            ContentRule.MEANING_INTERFACE,
            _add_nas_step_with_two_stations,
            id="message-can-go-through-two-nodes",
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
        pytest.param(
            _add_bus,
            id="bus-between-known-nodes",
        ),
        pytest.param(
            lambda files: _add_link(
                files, via=[[1, 1]], only_for=["4g/6b"], hidden=True
            ),
            id="hidden-link-for-variant-without-file",
        ),
        pytest.param(
            lambda files: _remove_signature(files, observable=False),
            id="no-signature-and-no-observable-step",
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
    """Replace the written entries of one adapter by generated ones.

    Each message of the adapter gets an entry. Return the IEs of `KEY`.
    """
    sample = files[ENTRY]
    adapter = files[f"adapters/{sample['protocol']}.yaml"]
    for item in adapter["message"]["types"].values():
        key = item["type"]
        entry = files.pop(ENTRY.replace(KEY, key), sample)
        files[_get_generated_path(key)] = copy.deepcopy(entry) | {
            "spec_key": key
        }
    return files[_get_generated_path(KEY)]["ies"]


def _get_generated_path(spec_key: str) -> str:
    return f"spec-catalog/generated/{spec_key}.yaml"


def _list_spec_issues(files: Files) -> list[ContentIssue]:
    issues = _validate(files).issues
    return [item for item in issues if item.rule is ContentRule.MEANING_SPEC]


def _add_override(files: Files, **fields: Any) -> None:
    _add_generated(files)
    files[OVERRIDE] = {"schema_version": 1, "spec_key": KEY} | fields


def _get_entry(files: Files) -> SpecEntry:
    return _validate(files).content.map_spec_entries()[KEY]


def test_given_override_when_checked_then_entry_has_additions() -> None:
    files = load_example_content()
    part = {"id": "radio", "name": "Radio", "presence": "C"}
    _add_override(
        files,
        direction="to the core",
        ies=[
            {
                "ie": "Cause",
                "name": "Reason",
                "ref": "9.9",
                "field_hints": ["reason"],
                "children": [part],
            },
            {"ie": "Cause/radio", "name": "Radio network"},
        ],
    )
    # The example has a step that needs the name.
    _step(files, 2)["key_ies"] = [{"ie": "Radio network"}]

    entry = _get_entry(files)

    assert _list_spec_issues(files) == []
    assert not _validate(files).has_errors
    assert entry.direction == "to the core"
    cause = next(ie for ie in entry.ies if ie.id == "Cause")
    assert (cause.name, cause.ref) == ("Reason", "9.9")
    assert cause.presence == "M"
    assert cause.field_hints == ("reason",)
    assert [ie.name for ie in cause.children] == ["Radio network"]
    assert not entry.generated.reviewed


@pytest.mark.parametrize("field", ["presence", "type", "attrs", "id"])
def test_given_override_of_structure_when_checked_then_error(
    field: str,
) -> None:
    files = load_example_content()
    _add_override(files, ies=[{"ie": "Cause", "name": "Cause", field: "O"}])

    report = _validate(files)

    assert report.has_errors
    (issue,) = [i for i in report.issues if i.severity is Severity.ERROR]
    assert issue.rule is ContentRule.SCHEMA_CONTRACT
    assert f"ies.0.{field}" in issue.message


def test_given_exception_when_checked_then_presence_changes() -> None:
    files = load_example_content()
    group = {"reason": "Because", "presence": "C", "condition": "Table 1"}
    _add_override(files, exceptions=[group | {"ies": ["Cause"]}])

    cause = next(ie for ie in _get_entry(files).ies if ie.id == "Cause")

    assert _list_spec_issues(files) == []
    assert (cause.presence, cause.condition) == ("C", "Table 1")


@pytest.mark.parametrize(
    "fields",
    [
        {"exceptions": [{"presence": "O", "ies": ["Cause"]}]},
        {"exceptions": [{"reason": "x", "presence": "C", "ies": ["Cause"]}]},
        {"ies": [{"ie": "Cause"}]},
        {"ies": [{"ie": "Cause", "name": "a"}, {"ie": "Cause", "ref": "b"}]},
    ],
)
def test_given_incomplete_override_when_checked_then_error(
    fields: dict[str, Any],
) -> None:
    files = load_example_content()
    _add_override(files, **fields)

    issues = _validate(files).issues

    assert ContentRule.SCHEMA_CONTRACT in {issue.rule for issue in issues}


@pytest.mark.parametrize(
    ("fields", "message"),
    [
        ({"ies": [{"ie": "No", "name": "No"}]}, "has no IE No"),
        ({"ies": [{"ie": "Cause/No", "name": "No"}]}, "has no IE Cause/No"),
        ({"spec_key": "s1ap.Other"}, "no generator makes s1ap.Other"),
        (
            {
                "exceptions": [
                    {"reason": "x", "presence": "M", "ies": ["Cause"]}
                ]
            },
            "has this presence of Cause already",
        ),
    ],
)
def test_given_override_that_does_not_fit_when_checked_then_error(
    fields: dict[str, Any], message: str
) -> None:
    files = load_example_content()
    _add_override(files, **fields)
    _move(files, OVERRIDE, f"{OVERRIDES}/{files[OVERRIDE]['spec_key']}.yaml")

    (issue,) = _list_spec_issues(files)

    assert issue.severity is Severity.ERROR
    assert message in issue.message


def test_given_parts_twice_or_same_path_when_checked_then_error() -> None:
    files = load_example_content()
    part = {"id": "a/b", "name": "a", "presence": "M"}
    override = [{"ie": "Cause", "children": [part]}]
    _add_override(files, ies=[*override, {"ie": "Cause/a/b", "name": "A"}])
    ies = files[_get_generated_path(KEY)]["ies"]
    assert _list_spec_issues(files) == []

    cause = next(ie for ie in ies if ie["id"] == "Cause")
    cause["children"] = [part, part]

    messages = [issue.message for issue in _list_spec_issues(files)]
    assert "has the parts of Cause already" in messages[0]
    assert "has 2 IE Cause/a/b" in messages[1]


def test_given_review_when_entry_changes_then_not_reviewed() -> None:
    files = load_example_content()
    review = {
        "reviewed_by": "admin",
        "reviewed_on": "2026-12-30",
        "entry_hash": "0" * 12,
    }
    _add_override(files, review=review)

    (issue,) = _list_spec_issues(files)
    assert issue.severity is Severity.WARNING
    assert not _get_entry(files).generated.reviewed

    review["entry_hash"] = issue.message[-12:]
    assert _list_spec_issues(files) == []
    assert _get_entry(files).generated.reviewed

    files[_get_generated_path(KEY)]["ies"][0]["presence"] = "O"
    assert len(_list_spec_issues(files)) == 1
    assert not _get_entry(files).generated.reviewed


def test_given_written_and_generated_entry_when_checked_then_error() -> None:
    files = load_example_content()
    written = copy.deepcopy(files[ENTRY])
    _add_generated(files)
    files[ENTRY] = written

    (issue,) = _list_spec_issues(files)

    assert issue.message == f"{KEY} has a generated entry, so write an override"


def test_given_wrong_name_of_override_when_checked_then_error() -> None:
    files = load_example_content()
    _add_override(files, name="A")
    _move(files, OVERRIDE, f"{OVERRIDES}/s1ap.Other.yaml")

    rules = {issue.rule for issue in _validate(files).issues}

    assert ContentRule.REFERENCE_NAME in rules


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


def _build_catalogue(files: Files) -> Any:
    """Return a privacy catalogue that fits the adapters of the example."""
    names = {
        name
        for path, document in files.items()
        if path.startswith("adapters/") and "adapter" in document
        for name in document["ids"]
    }
    document = copy.deepcopy(PRIVACY_DOCUMENT)
    return document | {"identifiers": {"masked": {}, "kept": sorted(names)}}


def test_given_identifier_when_catalogue_lacks_it_then_reported() -> None:
    files = load_example_content()
    catalogue = _build_catalogue(files)
    files["adapters/privacy.yaml"] = catalogue
    assert not _validate(files).has_errors

    lost = catalogue["identifiers"]["kept"].pop()
    catalogue["identifiers"]["kept"].append("unknown")

    issues = [
        item
        for item in _validate(files).issues
        if item.rule is ContentRule.REFERENCE_PRIVACY
    ]
    assert any(lost in item.message for item in issues)
    assert any("declares unknown" in item.message for item in issues)
