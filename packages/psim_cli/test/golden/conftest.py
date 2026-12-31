import fcntl
from pathlib import Path

import pytest

from psim_cli.test.golden.golden_run import build_content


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
