import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "check_expected_results.sh"
EXPECTED = "test/golden/lab/4g/3a/expected/message-index.jsonl"
GOLDEN_BRANCH = "test/PSIM-17-update-golden-3a"


def _run_git(directory: Path, *arguments: str) -> None:
    identity = ("-c", "user.name=test", "-c", "user.email=test@example.org")
    subprocess.run(  # noqa: S603 - fixed program and arguments
        ["git", *identity, *arguments],  # noqa: S607 - git of the machine
        cwd=directory,
        check=True,
        capture_output=True,
    )


@pytest.mark.parametrize(
    ("file", "branch", "code"),
    [
        (EXPECTED, "feat/PSIM-17-add-3a-adapters", 1),
        (EXPECTED, GOLDEN_BRANCH, 0),
        ("test/golden/lab/4g/3a/topology.yaml", "feat/PSIM-1-a", 0),
    ],
)
def test_given_changed_file_when_checked_then_branch_decides(
    file: str, branch: str, code: int, tmp_path: Path
) -> None:
    _run_git(tmp_path, "init", "--initial-branch=base")
    _run_git(tmp_path, "commit", "--allow-empty", "--message=base")
    _run_git(tmp_path, "checkout", "-b", "change")
    path = tmp_path / file
    path.parent.mkdir(parents=True)
    path.write_text("a change")
    _run_git(tmp_path, "add", ".")
    _run_git(tmp_path, "commit", "--message=change")

    result = subprocess.run(  # noqa: S603 - the script of this test
        [SCRIPT, "base", branch],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == code
    assert (file in result.stderr) is bool(code)
