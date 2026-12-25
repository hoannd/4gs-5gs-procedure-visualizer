import pytest

from check_branch_name import list_branch_name_errors


@pytest.mark.parametrize(
    "name",
    [
        "main",
        "release/1.4",
        "feat/PSIM-123-add-session-timeout",
        "test/PSIM-9-update-golden-attach",
        "backport/1.4/PSIM-456-handle-null-seid",
    ],
)
def test_given_valid_name_when_listed_then_no_error(name: str) -> None:
    assert list_branch_name_errors(name) == []


@pytest.mark.parametrize(
    ("name", "rule"),
    [
        ("develop", "SCM.BR.08"),
        ("hotfix/PSIM-4-handle-null-seid", "SCM.BR.08"),
        ("feat/add-session-timeout", "SCM.BR.08"),
        ("Feat/PSIM-1-add-session-timeout", "SCM.BR.08"),
        ("feat/psim-1-add-session-timeout", "SCM.BR.08"),
        ("feat/CUDP-1-add-session-timeout", "SCM.BR.08"),
        ("feat/PSIM-1-add_session_timeout", "SCM.BR.08"),
        ("feat/PSIM-1-add-timeout\n", "SCM.BR.08"),
        ("release/v1.4", "SCM.BR.08"),
        ("release/1.4.1", "SCM.BR.08"),
        ("feat/PSIM-1-timeout", "SCM.BR.04"),
        ("feat/PSIM-1-add-a-b-c-d-e-f", "SCM.BR.04"),
        ("fix/PSIM-456-fix-null-seid", "SCM.BR.04"),
        ("feat/PSIM-1-add-" + "x" * 60, "SCM.BR.08"),
    ],
)
def test_given_wrong_name_when_listed_then_rule_reported(
    name: str, rule: str
) -> None:
    errors = list_branch_name_errors(name)

    assert len(errors) == 1
    assert errors[0].startswith(rule)
