import pytest

from check_branch_name import list_branch_name_errors


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("main", id="trunk"),
        pytest.param("release/1.4", id="release"),
        pytest.param("feat/PSIM-123-add-session-timeout", id="short"),
        pytest.param("test/PSIM-9-update-golden-attach", id="golden"),
        pytest.param("backport/1.4/PSIM-456-handle-null-seid", id="backport"),
    ],
)
def test_given_valid_name_when_checked_then_no_error(name: str) -> None:
    assert list_branch_name_errors(name) == []


@pytest.mark.parametrize(
    ("name", "want"),
    [
        pytest.param("develop", "SCM.BR.08", id="second_trunk"),
        pytest.param("hotfix/PSIM-4-handle-seid", "SCM.BR.08", id="hotfix"),
        pytest.param("feat/add-session-timeout", "SCM.BR.08", id="no_issue"),
        pytest.param("Feat/PSIM-1-add-timeout", "SCM.BR.08", id="upper_type"),
        pytest.param("feat/psim-1-add-timeout", "SCM.BR.08", id="lower_key"),
        pytest.param("feat/CUDP-1-add-timeout", "SCM.BR.08", id="other_key"),
        pytest.param("feat/PSIM-1-add_timeout", "SCM.BR.08", id="underscore"),
        pytest.param("feat/PSIM-1-add-timeout\n", "SCM.BR.08", id="line_end"),
        pytest.param("release/v1.4", "SCM.BR.08", id="release_with_v"),
        pytest.param("release/1.4.1", "SCM.BR.08", id="release_with_patch"),
        pytest.param("feat/PSIM-1-timeout", "SCM.BR.04", id="one_word"),
        pytest.param("feat/PSIM-1-a-b-c-d-e-f-g", "SCM.BR.04", id="7_words"),
        pytest.param("fix/PSIM-4-fix-seid", "SCM.BR.04", id="repeated_type"),
        pytest.param("feat/PSIM-1-add-" + "x" * 60, "SCM.BR.08", id="long"),
    ],
)
def test_given_wrong_name_when_checked_then_rule_reported(
    name: str, want: str
) -> None:
    errors = list_branch_name_errors(name)

    assert len(errors) == 1
    assert errors[0].startswith(want)
