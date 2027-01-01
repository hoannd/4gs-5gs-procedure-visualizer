import fcntl
import os
from collections import Counter
from collections.abc import Iterator
from pathlib import Path

import pytest

from psim_cli.test.golden.golden_evidence import write_expected_evidence
from psim_cli.test.golden.golden_run import (
    GOLDEN,
    build_content,
    run_pipeline,
    write_expected,
)
from psim_cli.test.golden.golden_traces import ALL_TRACES, KEY_LOG, Golden

# The mark of a test for a row of table G3-2, and the name in its report.
INVARIANT = "invariant"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--update",
        action="store_true",
        help="write expected/ from this run, for the review of the Owner",
    )


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Keep the tests of one trace in one process, so it runs only once."""
    for item in items:
        if isinstance(item, pytest.Function) and "golden" in item.fixturenames:
            trace = item.callspec.params["golden"]
            item.add_marker(pytest.mark.xdist_group(trace))
        for mark in item.iter_markers(INVARIANT):
            item.user_properties.append((INVARIANT, mark.args[0]))


def pytest_terminal_summary(
    terminalreporter: pytest.TerminalReporter,
) -> None:
    """Say how many tests each row of table G3-2 has, and their results."""
    counts = Counter(
        (str(row), report.outcome)
        for reports in terminalreporter.stats.values()
        for report in reports
        if isinstance(report, pytest.TestReport)
        and (report.when == "call" or not report.passed)
        for name, row in report.user_properties
        if name == INVARIANT
    )
    if counts:
        terminalreporter.section("invariants of table G3-2")
    for (row, outcome), count in sorted(counts.items()):
        terminalreporter.write_line(f"{row}: {count} {outcome}")


@pytest.fixture(scope="session")
def content(tmp_path_factory: pytest.TempPathFactory, worker_id: str) -> Path:
    """Return the content that the first process built for all of them."""
    base = tmp_path_factory.getbasetemp()
    # Each process of pytest-xdist has its own directory in a common one.
    directory = (base if worker_id == "master" else base.parent) / "content"
    done = directory / "done"
    directory.mkdir(exist_ok=True)
    with (directory / "lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not done.exists():
            build_content(directory)
            done.touch()
    return directory


@pytest.fixture(scope="session")
def server_url() -> str:
    """Return the PostgreSQL server for the databases of the runs."""
    url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not url:
        pytest.fail("start these tests with `make test-golden`")
    return url


@pytest.fixture(
    scope="session",
    params=ALL_TRACES,
)
def golden(
    request: pytest.FixtureRequest,
    tmp_path_factory: pytest.TempPathFactory,
    content: Path,
    server_url: str,
) -> Iterator[Golden]:
    """Yield what the nine stages made of a trace. Each trace runs once."""
    directory = GOLDEN / request.param
    key_log = directory / KEY_LOG
    for run in run_pipeline(
        directory,
        tmp_path_factory.mktemp("data"),
        server_url,
        last_level=6,
        content=content,
        key_log=key_log if key_log.exists() else None,
    ):
        expected = directory / "expected"
        if request.config.getoption("--update"):
            write_expected(run, expected)
            write_expected_evidence(run, expected)
        yield Golden(run, expected)
