from pathlib import Path
from typing import Any

from ruamel.yaml import YAML

WORKFLOWS = Path(__file__).parents[3] / ".github" / "workflows"


def _read_workflow(name: str) -> dict[str, Any]:
    workflow: dict[str, Any] = YAML(typ="safe").load(WORKFLOWS / name)
    return workflow


def test_given_ci_when_a_job_is_added_then_the_last_job_waits_for_it() -> None:
    jobs = _read_workflow("ci.yaml")["jobs"]

    last = jobs.pop("test-all-jobs")

    assert last["needs"] == list(jobs)
    assert last["if"] == "always()"


def test_given_new_description_when_edited_then_only_its_check_runs() -> None:
    ci = _read_workflow("ci.yaml")["on"]["pull_request"]
    pull_request = _read_workflow("pull-request.yaml")

    assert "edited" not in ci["types"]
    assert "edited" in pull_request["on"]["pull_request"]["types"]
    assert list(pull_request["jobs"]) == ["lint-commit-msg"]
