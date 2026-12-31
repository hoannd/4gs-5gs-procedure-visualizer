import asyncio
from collections.abc import Iterator

import procrastinate
import pytest
from sqlalchemy import Engine, text

from psim_adapters.procrastinate_jobs_adapter import (
    RUN_STAGE_TASK,
    ProcrastinateJobsAdapter,
)
from psim_core.model.errors import (
    ConflictError,
    NotFoundError,
    TemporaryError,
)
from psim_core.model.jobs import (
    ClientKey,
    IngestRequest,
    JobId,
    JobRequest,
    UploadReference,
)
from psim_core.model.vocabulary import JobState, Stage, TraceClass
from psim_core.test.catalog_entries_contract import INSTANCE_ID
from psim_core.test.catalog_samples import TRACE_ID

pytestmark = pytest.mark.integration

INDEX = JobRequest(
    stage=Stage.INDEX, trace_id=TRACE_ID, parameters={"manifest_id": "mf-1"}
)
DETAIL = JobRequest(
    stage=Stage.DETAIL, trace_id=TRACE_ID, instance_id=INSTANCE_ID
)
OTHER = INDEX.model_copy(update={"trace_id": f"sha256:{'0' * 64}"})


@pytest.fixture
def jobs(
    engine: Engine, database_url: str
) -> Iterator[ProcrastinateJobsAdapter]:
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE procrastinate_jobs CASCADE"))
    connector = procrastinate.SyncPsycopgConnector(conninfo=database_url)
    with procrastinate.App(connector=connector).open() as app:
        yield ProcrastinateJobsAdapter(app)


def _run_worker(
    database_url: str, count: int, *, fails: bool = False
) -> tuple[list[str], int]:
    """Run a number of jobs. Return the stages and the largest overlap."""
    app = procrastinate.App(
        connector=procrastinate.PsycopgConnector(conninfo=database_url)
    )
    stages: list[str] = []
    running: dict[str, int] = {}
    overlap = 0
    finished = asyncio.Event()

    @app.task(name=RUN_STAGE_TASK)
    async def run_stage(request: dict[str, str]) -> None:
        nonlocal overlap
        trace_id = request["trace_id"]
        running[trace_id] = running.get(trace_id, 0) + 1
        overlap = max(overlap, running[trace_id])
        await asyncio.sleep(0.05)
        running[trace_id] -= 1
        stages.append(request["stage"])
        if len(stages) == count:
            finished.set()
        if fails:
            raise RuntimeError("the stage failed")

    async def run() -> None:
        async with app.open_async(), asyncio.timeout(20):
            worker = asyncio.create_task(
                app.run_worker_async(
                    concurrency=4,
                    fetch_job_polling_interval=0.05,
                    install_signal_handlers=False,
                )
            )
            await finished.wait()
            worker.cancel()
            await asyncio.wait([worker])

    asyncio.run(run())
    return stages, overlap


def test_given_request_when_queued_then_same_request_returns(
    jobs: ProcrastinateJobsAdapter,
) -> None:
    job = jobs.retrieve(jobs.enqueue(DETAIL))

    assert job.request == DETAIL
    assert job.state is JobState.QUEUED
    assert job.attempts == 0


def test_given_jobs_of_one_trace_when_run_then_one_at_a_time_in_order(
    jobs: ProcrastinateJobsAdapter, database_url: str
) -> None:
    job_ids = [jobs.enqueue(INDEX), jobs.enqueue(DETAIL), jobs.enqueue(INDEX)]

    stages, overlap = _run_worker(database_url, 3)

    assert stages == ["index", "detail", "index"]
    assert overlap == 1
    for job_id in job_ids:
        assert jobs.retrieve(job_id).state is JobState.SUCCEEDED


def test_given_job_that_fails_when_run_then_state_is_failed(
    jobs: ProcrastinateJobsAdapter, database_url: str
) -> None:
    job_id = jobs.enqueue(OTHER)

    _run_worker(database_url, 1, fails=True)

    assert jobs.retrieve(job_id).state is JobState.FAILED


def test_given_waiting_job_when_cancelled_then_it_never_runs(
    jobs: ProcrastinateJobsAdapter, database_url: str
) -> None:
    job_id = jobs.enqueue(INDEX)

    assert jobs.cancel(job_id)
    assert not jobs.cancel(job_id)

    jobs.enqueue(DETAIL)
    assert _run_worker(database_url, 1) == (["detail"], 1)
    assert jobs.retrieve(job_id).state is JobState.CANCELLED


def test_given_key_of_client_when_asked_then_job_of_that_person(
    jobs: ProcrastinateJobsAdapter, database_url: str
) -> None:
    key = ClientKey(subject="lan", key="k" * 16, fingerprint="1" * 64)
    jobs.enqueue(INDEX)
    job_id = jobs.enqueue(INDEX.model_copy(update={"client_key": key}))

    _run_worker(database_url, 2)

    known = jobs.retrieve_by_key("lan", key.key)
    assert known
    assert (known.job_id, known.request.client_key) == (job_id, key)
    assert jobs.retrieve_by_key("minh", key.key) is None
    assert jobs.retrieve_by_key("lan", "other") is None


def test_given_jobs_of_s1_when_open_ones_asked_then_no_other(
    jobs: ProcrastinateJobsAdapter,
) -> None:
    file = UploadReference(upload_id=f"up-{'1' * 32}", capture_point="core")
    ingest = JobRequest(
        stage=Stage.INGEST,
        ingest=IngestRequest(trace_class=TraceClass.LAB, files=(file,)),
    )
    jobs.cancel(jobs.enqueue(ingest))
    jobs.enqueue(INDEX)
    waiting = jobs.enqueue(ingest)

    (job,) = jobs.retrieve_open_ingests()

    assert (job.job_id, job.request) == (waiting, ingest)


def test_given_unknown_job_when_read_then_not_found(
    jobs: ProcrastinateJobsAdapter,
) -> None:
    with pytest.raises(NotFoundError):
        jobs.retrieve(JobId(10**9))
    assert not jobs.cancel(JobId(10**9))


def test_given_other_job_of_worker_when_used_then_not_found(
    jobs: ProcrastinateJobsAdapter, engine: Engine
) -> None:
    job_id = jobs.enqueue(INDEX)
    with engine.begin() as connection:
        connection.execute(
            text("UPDATE procrastinate_jobs SET task_name = 'other'")
        )

    with pytest.raises(NotFoundError):
        jobs.retrieve(job_id)
    assert not jobs.cancel(job_id)


def test_given_jobs_of_two_traces_when_removed_then_only_ended_ones(
    jobs: ProcrastinateJobsAdapter,
) -> None:
    waiting, cancelled, other = (
        jobs.enqueue(request) for request in (INDEX, DETAIL, OTHER)
    )
    jobs.cancel(cancelled)

    listed = jobs.retrieve_trace_jobs(TRACE_ID)

    assert [(job.job_id, job.state) for job in listed] == [
        (waiting, JobState.QUEUED),
        (cancelled, JobState.CANCELLED),
    ]
    with pytest.raises(ConflictError):
        jobs.remove(waiting)
    jobs.remove(cancelled)
    jobs.remove(cancelled)
    (left,) = jobs.retrieve_trace_jobs(TRACE_ID)
    assert left.job_id == waiting
    assert jobs.retrieve(other).request == OTHER


def test_given_lost_server_when_queued_then_temporary_error(
    jobs: ProcrastinateJobsAdapter, engine: Engine
) -> None:
    with engine.begin() as connection:
        connection.execute(
            text("ALTER TABLE procrastinate_jobs RENAME TO hidden_jobs")
        )
    try:
        with pytest.raises(TemporaryError):
            jobs.retrieve(JobId(1))
    finally:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE hidden_jobs RENAME TO procrastinate_jobs")
            )
