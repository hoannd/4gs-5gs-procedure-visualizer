import io

import pytest

from choose_jobs import choose_jobs, run


@pytest.mark.parametrize(
    ("paths", "jobs"),
    [
        (["docs/plans/STATUS.md", "CLAUDE.md", ".claude/a.md"], set()),
        (["docs/plans/STATUS.md", "packages/psim_core/a.py"], {"e2e"}),
        (["test/golden/lab/4g/3a/expected/a.json"], {"e2e"}),
        (["content/story.yaml"], {"e2e"}),
        (["apps/web/CLAUDE.md"], {"e2e"}),
        (["docs/a.md", "deploy/README.md"], {"e2e", "staging"}),
        (
            ["packages/psim_adapters/postgres/migrations/1.sql"],
            {"e2e", "staging"},
        ),
        (["uv.lock"], {"e2e", "staging"}),
        (["apps/web/package-lock.json"], {"e2e", "staging"}),
        ([".github/workflows/ci.yaml"], {"e2e", "staging"}),
        ([], {"e2e", "staging"}),
    ],
)
def test_given_changed_paths_when_chosen_then_only_needed_jobs_run(
    paths: list[str], jobs: set[str]
) -> None:
    chosen = choose_jobs(paths)

    assert {job for job, is_needed in chosen.items() if is_needed} == jobs


def test_given_output_of_git_when_run_then_lines_for_github(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("docs/a b.md\0docs/c.md\0"))

    assert run([]) == 0
    assert capsys.readouterr().out == "e2e=false\nstaging=false\n"
