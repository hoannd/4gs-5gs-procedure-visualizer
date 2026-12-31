"""Test the tasks of the worker on a real queue."""

import asyncio
import os
from collections.abc import Callable, Iterator

import procrastinate
import pytest
from sqlalchemy import text

from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.procrastinate_jobs_adapter import (
    ProcrastinateJobsAdapter,
    open_jobs_adapter,
)
from psim_adapters.test.database.temporary_database import create_database
from psim_core.model.jobs import (
    IngestRequest,
    JobId,
    JobRequest,
    UploadReference,
)
from psim_core.model.vocabulary import JobState, Stage, TraceClass
from psim_core.test.catalog_samples import TRACE_ID
from psim_worker import queue
from psim_worker.stage_runner import StageFailedError

pytestmark = pytest.mark.integration

PROBE = JobRequest(stage=Stage.PROBE, trace_id=TRACE_ID)
INGEST = JobRequest(
    stage=Stage.INGEST,
    ingest=IngestRequest(
        trace_class=TraceClass.LAB,
        files=(
            UploadReference(upload_id=f"up-{'0' * 32}", capture_point="core"),
        ),
    ),
)
WAIT_SECONDS = 20


@pytest.fixture
def database_url() -> Iterator[str]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-database`")
    for url in create_database(server_url):
        migrate_database(url)
        yield url


@pytest.fixture
def jobs(database_url: str) -> Iterator[ProcrastinateJobsAdapter]:
    with open_jobs_adapter(database_url) as adapter:
        yield adapter


def _do_nothing() -> None:
    pass


def _ignore(_: JobId) -> None:
    pass


async def _run_until(
    app: procrastinate.App, is_done: Callable[[], bool]
) -> None:
    async with app.open_async(), asyncio.timeout(WAIT_SECONDS):
        worker = asyncio.create_task(
            app.run_worker_async(
                fetch_job_polling_interval=0.05, install_signal_handlers=False
            )
        )
        while not await asyncio.to_thread(is_done):  # noqa: ASYNC110 - polls SQL
            await asyncio.sleep(0.05)
        worker.cancel()
        await asyncio.wait([worker])


def test_given_queued_ingest_when_worker_runs_then_handler_gets_request(
    jobs: ProcrastinateJobsAdapter, database_url: str
) -> None:
    calls: list[tuple[JobId, JobRequest]] = []
    alive: list[bool] = []
    job_id = jobs.enqueue(INGEST)
    before = jobs.has_worker()

    def run_stage(job_id: JobId, request: JobRequest) -> None:
        alive.append(jobs.has_worker())
        calls.append((job_id, request))

    app = queue.build_app(
        database_url, run_stage, _ignore, _do_nothing, _do_nothing
    )
    asyncio.run(
        _run_until(
            app, lambda: jobs.retrieve(job_id).state is JobState.SUCCEEDED
        )
    )

    assert calls == [(job_id, INGEST)]
    assert (before, alive) == (False, [True])


@pytest.mark.parametrize(("limit", "runs"), [(0, 1), (1, 2), (3, 4)])
def test_given_job_that_fails_when_run_then_limit_of_kind_holds(
    jobs: ProcrastinateJobsAdapter,
    database_url: str,
    monkeypatch: pytest.MonkeyPatch,
    limit: int,
    runs: int,
) -> None:
    monkeypatch.setattr(queue, "_FIRST_WAIT_SECONDS", 0)
    count = 0

    def fail(_: JobId, __: JobRequest) -> None:
        nonlocal count
        count += 1
        raise StageFailedError("tool.failed", limit)

    job_id = jobs.enqueue(PROBE)
    app = queue.build_app(database_url, fail, _ignore, _do_nothing, _do_nothing)
    asyncio.run(
        _run_until(app, lambda: jobs.retrieve(job_id).state is JobState.FAILED)
    )

    assert count == runs


@pytest.mark.parametrize(
    ("attempts", "state"), [(1, JobState.QUEUED), (3, JobState.FAILED)]
)
def test_given_job_of_dead_worker_when_recovered_then_again_or_dropped(
    jobs: ProcrastinateJobsAdapter,
    database_url: str,
    attempts: int,
    state: JobState,
) -> None:
    job_id = jobs.enqueue(PROBE)
    engine = build_engine(database_url)
    with engine.begin() as connection:
        connection.execute(
            text(
                "UPDATE procrastinate_jobs "
                "SET status = 'doing', attempts = :attempts"
            ),
            {"attempts": attempts},
        )
    engine.dispose()
    dropped: list[JobId] = []
    app = queue.build_app(
        database_url, lambda *_: None, dropped.append, _do_nothing, _do_nothing
    )

    async def recover() -> None:
        async with app.open_async():
            await app.tasks["psim.recover_jobs"](timestamp=0)

    asyncio.run(recover())

    assert jobs.retrieve(job_id).state is state
    assert dropped == ([job_id] if state is JobState.FAILED else [])
