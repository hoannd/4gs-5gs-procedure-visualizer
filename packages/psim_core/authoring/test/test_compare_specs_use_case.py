import copy
from typing import Any

import pytest

from psim_core.authoring.usecases.compare_specs_use_case import (
    CompareSpecsUseCase,
    SpecChanges,
)
from psim_core.model.errors import InputDataError
from psim_core.model.spec_generation import DifferenceKind
from psim_core.test.fake_content_sources_adapter import (
    FakeContentSourcesAdapter,
    load_example_content,
)

KEY = "s1ap.UEContextReleaseRequest"
ENTRY = f"spec-catalog/entries/{KEY}.yaml"


def _compare(old: dict[str, Any], new: dict[str, Any]) -> SpecChanges:
    sources = (FakeContentSourcesAdapter(files) for files in (old, new))
    return CompareSpecsUseCase(*sources).execute()


def test_given_same_content_when_compared_then_no_change() -> None:
    files = load_example_content()

    changes = _compare(files, copy.deepcopy(files))

    assert changes == SpecChanges((), (), {}, (), {}, (), 5)


def test_given_new_version_when_compared_then_each_change() -> None:
    old, new = load_example_content(), load_example_content()
    for path in new:
        if path.startswith("spec-catalog/entries/s1ap"):
            new[path]["source"]["version"] = "19.9.0"
    ies = new[ENTRY]["ies"]
    ies[0]["presence"] = "O"
    ies[1]["id"] = "New"
    del new["spec-catalog/entries/s1ap.UEContextReleaseComplete.yaml"]

    changes = _compare(old, new)

    assert changes.removed == ("s1ap.UEContextReleaseComplete",)
    version = old[ENTRY]["source"]["version"]
    assert changes.versions == {"TS 36.413": (version, "19.9.0")}
    assert [
        (item.ie, item.kind, item.reference, item.spec)
        for item in changes.differences
    ] == [
        ("MME-UE-S1AP-ID", DifferenceKind.PRESENCE, "M", "O"),
        ("New", DifferenceKind.ADDED, None, None),
        ("eNB-UE-S1AP-ID", DifferenceKind.REMOVED, None, None),
    ]


def test_given_exception_and_review_when_compared_then_in_result() -> None:
    old, new = load_example_content(), load_example_content()
    entry = new.pop(ENTRY)
    entry["generated"]["reviewed"] = True
    new[f"spec-catalog/generated/{KEY}.yaml"] = entry
    new[f"spec-catalog/overrides/{KEY}.yaml"] = {
        "schema_version": 1,
        "spec_key": KEY,
        "exceptions": [{"reason": "x", "presence": "O", "ies": ["Cause"]}],
    }

    changes = _compare(old, new)

    assert changes.reviewed == (KEY,)
    assert [item.reason for item in changes.exceptions[KEY]] == ["x"]
    assert [item.ie for item in changes.differences] == ["Cause"]


def test_given_invalid_content_when_compared_then_error() -> None:
    files = load_example_content()
    broken = copy.deepcopy(files)
    del broken[ENTRY]["ies"]

    with pytest.raises(InputDataError, match="ies"):
        _compare(broken, files)
