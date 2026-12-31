import json
from pathlib import Path, PurePosixPath
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from psim_core.authoring.content_issue import ContentRule
from psim_core.authoring.meaning_rules import compute_step_hash
from psim_core.authoring.usecases.build_content_use_case import (
    BuildScenariosUseCase,
    BuildSpecsUseCase,
)
from psim_core.authoring.usecases.preview_variant_use_case import (
    PreviewVariantUseCase,
)
from psim_core.authoring.usecases.validate_content_use_case import (
    ValidateContentUseCase,
)
from psim_core.model.artifact_paths import (
    get_scenario_directory,
    get_spec_directory,
)
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.json_schemas import build_json_schemas
from psim_core.model.scenario import BuiltVariant, ScenarioIndex
from psim_core.model.spec_entry import SpecEntry, SpecIndex
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_content_adapter import FakeContentAdapter
from psim_core.test.fake_content_sources_adapter import (
    FakeContentSourcesAdapter,
    load_example_content,
)
from psim_core.test.sad_contract import load_yaml_example

LIFELINES = "scenario-packs/core/lifelines.yaml"
VARIANT = "scenario-packs/core/4g/case-03/3a.yaml"
REV = "0123456789ab"
NEXT_REV = "ba9876543210"


class Workspace:
    """The example, a store and the use cases around them."""

    def __init__(self, directory: Path) -> None:
        self.files: dict[str, Any] = load_example_content()
        self.artifacts = FakeArtifactsAdapter(directory)
        self.validate = ValidateContentUseCase(
            FakeContentSourcesAdapter(self.files),
            FakeContentAdapter(self.artifacts),
        )
        self.scenarios = BuildScenariosUseCase(self.validate, self.artifacts)
        self.specs = BuildSpecsUseCase(self.validate, self.artifacts)

    @property
    def steps(self) -> Any:
        return self.files[VARIANT]["screens"][0]["steps"]


@pytest.fixture
def workspace(tmp_path: Path) -> Workspace:
    return Workspace(tmp_path)


def test_given_example_when_built_then_files_follow_contract(
    workspace: Workspace,
) -> None:
    workspace.scenarios.execute(REV)

    directory = get_scenario_directory(REV)
    names = {str(p.relative_to(directory)) for p in workspace.artifacts.files}
    assert names == {"index.json", "4g/3a.json"}
    data = workspace.artifacts.retrieve(directory / "4g/3a.json")
    built = BuiltVariant.from_json(data)
    assert built.content_rev == REV
    assert [item.label for item in built.screens[0].lifelines] == [
        "UE",
        "eNB",
        "MME",
        "S-GW",
        "P-GW",
    ]
    assert len(built.screens[0].steps) == 9
    index = ScenarioIndex.from_json(
        workspace.artifacts.retrieve(directory / "index.json")
    )
    assert [item.path for item in index.variants] == ["4g/3a.json"]


def test_given_nas_message_when_built_then_step_names_the_station(
    workspace: Workspace,
) -> None:
    workspace.files[LIFELINES]["passes"] = {"NAS": ["enb"]}
    workspace.files["adapters/interfaces.yaml"]["interfaces"].append(
        {"interface": "NAS", "between": [["ue", "mme"]]}
    )
    workspace.steps.append(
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

    workspace.scenarios.execute(REV)

    directory = get_scenario_directory(REV)
    built = json.loads(workspace.artifacts.retrieve(directory / "4g/3a.json"))
    steps = built["screens"][0]["steps"]
    assert [step["id"] for step in steps if "through" in step] == ["s10"]
    assert steps[-1]["through"] == "enb"


def test_given_variant_without_optional_parts_when_built_then_absent(
    workspace: Workspace,
) -> None:
    variant = workspace.files[VARIANT]
    del variant["counterpart"], variant["tunnels"]
    for step in workspace.steps:
        if step["kind"] == "tunnel":
            for name in ("between", "name", "event"):
                del step[name]
            step.update(kind="action", at="sgw")

    workspace.scenarios.execute(REV)

    directory = get_scenario_directory(REV)
    built = json.loads(workspace.artifacts.retrieve(directory / "4g/3a.json"))
    index = json.loads(workspace.artifacts.retrieve(directory / "index.json"))
    assert {"counterpart", "tunnels"}.isdisjoint(built)
    assert "counterpart" not in index["variants"][0]


def test_given_built_files_when_checked_with_schema_then_valid(
    workspace: Workspace,
) -> None:
    workspace.scenarios.execute(REV)
    workspace.specs.execute(REV)

    schemas = build_json_schemas()
    built = schemas["built-content-1.json"]
    names = {
        get_scenario_directory(REV) / "index.json": "scenario_index_json",
        get_scenario_directory(REV) / "4g/3a.json": "variant_json",
        get_spec_directory(REV) / "index.json": "spec_index_json",
    }
    for path, data in workspace.artifacts.files.items():
        # A group has no rule at its root, so a test must name the file.
        schema = (
            built | {"$ref": f"#/$defs/{names[path]}"}
            if path in names
            else schemas["spec-entry-1.json"]
        )
        validator = Draft202012Validator(schema)
        validator.validate(json.loads(data))
        assert not validator.is_valid({})


def test_given_example_when_specs_built_then_entry_returns_unchanged(
    workspace: Workspace,
) -> None:
    workspace.specs.execute(REV)

    directory = get_spec_directory(REV)
    key = "s1ap.UEContextReleaseRequest"
    entry = SpecEntry.from_json(
        workspace.artifacts.retrieve(directory / f"{key}.json")
    )
    assert entry.list_ie_names() == {
        "MME UE S1AP ID",
        "eNB UE S1AP ID",
        "Cause",
    }
    index = SpecIndex.from_json(
        workspace.artifacts.retrieve(directory / "index.json")
    )
    assert len(index.entries) == 5
    assert key in {item.spec_key for item in index.entries}


def test_given_error_when_built_then_no_files(workspace: Workspace) -> None:
    workspace.steps[1]["match"]["msg_type"] = "s1ap.No"

    assert workspace.scenarios.execute(REV).has_errors
    assert workspace.artifacts.files == {}


def test_given_same_build_when_built_again_then_no_error(
    workspace: Workspace,
) -> None:
    workspace.scenarios.execute(REV)
    before = dict(workspace.artifacts.files)

    workspace.scenarios.execute(REV)

    assert workspace.artifacts.files == before


def test_given_other_content_when_built_with_same_rev_then_conflict(
    workspace: Workspace,
) -> None:
    workspace.scenarios.execute(REV)
    workspace.steps[0]["label"] = "Another label"

    with pytest.raises(ConflictError, match="other content"):
        workspace.scenarios.execute(REV)


@pytest.mark.parametrize("rev", ["", "main", "../0123456", "0123456-new"])
def test_given_rev_that_is_no_commit_when_built_then_error(
    workspace: Workspace, rev: str
) -> None:
    with pytest.raises(InputDataError):
        workspace.scenarios.execute(rev)
    with pytest.raises(InputDataError):
        workspace.specs.execute(rev)


def test_given_new_meaning_of_step_when_checked_then_stability_error(
    workspace: Workspace,
) -> None:
    workspace.scenarios.execute(REV)
    workspace.steps[0], workspace.steps[1] = (
        workspace.steps[1] | {"id": "s1"},
        workspace.steps[0] | {"id": "s2"},
    )

    report = workspace.scenarios.execute(NEXT_REV, REV)

    errors = [i for i in report.issues if i.rule is ContentRule.STABILITY_STEP]
    assert len(errors) == 2
    assert not workspace.artifacts.exists(get_scenario_directory(NEXT_REV))


def test_given_new_text_and_new_step_when_checked_then_stable(
    workspace: Workspace,
) -> None:
    workspace.scenarios.execute(REV)
    workspace.steps[0]["label"] = "Another label"
    workspace.steps.append(
        {
            "id": "s10",
            "kind": "note",
            "over": ["ue"],
            "label": "New",
            "text": "New",
        }
    )

    assert not workspace.scenarios.execute(NEXT_REV, REV).has_errors


def test_given_unknown_previous_build_when_checked_then_error(
    workspace: Workspace,
) -> None:
    with pytest.raises(NotFoundError):
        workspace.validate.execute(NEXT_REV)


def test_given_variant_when_previewed_then_resolved_data(
    workspace: Workspace,
) -> None:
    _, built = PreviewVariantUseCase(workspace.validate).execute("4g/3a")

    assert built is not None
    assert built.variant == "4g/3a"
    assert workspace.artifacts.files == {}


def test_given_unknown_variant_when_previewed_then_error(
    workspace: Workspace,
) -> None:
    with pytest.raises(NotFoundError, match="4g/9a"):
        PreviewVariantUseCase(workspace.validate).execute("4g/9a")


def test_given_error_when_previewed_then_only_report(
    workspace: Workspace,
) -> None:
    del workspace.steps[1]["match"]

    report, built = PreviewVariantUseCase(workspace.validate).execute("4g/3a")

    assert report.has_errors
    assert built is None


def test_given_step_of_sad_when_hashed_then_value_of_sad(
    workspace: Workspace,
) -> None:
    workspace.scenarios.execute(REV)
    data = workspace.artifacts.files[
        PurePosixPath(get_scenario_directory(REV)) / "4g/3a.json"
    ]
    (verification,) = load_yaml_example("D06", "step_hash")

    step = BuiltVariant.from_json(data).screens[0].steps[2]

    assert compute_step_hash(step) == verification["step_hash"]


def test_given_state_that_comes_back_when_built_then_index_has_the_middle(
    workspace: Workspace,
) -> None:
    index = _build_index(workspace, "0000001")
    assert "states_between" not in index["variants"][0]

    values = ["RRC-CONNECTED", "RRC-IDLE"]
    workspace.steps.extend(
        {
            "id": f"s{number}",
            "kind": "state",
            "at": "ue",
            "label": "Test",
            "set": {"rrc": value},
        }
        for number, value in enumerate(values, start=10)
    )

    index = _build_index(workspace, "0000002")
    after = index["variants"][0]["after"]
    assert index["variants"][0]["states_between"] == [
        after | {"rrc": "RRC-CONNECTED"}
    ]


def _build_index(workspace: Workspace, content_rev: str) -> Any:
    workspace.scenarios.execute(content_rev)
    path = get_scenario_directory(content_rev) / "index.json"
    return json.loads(workspace.artifacts.retrieve(path))
