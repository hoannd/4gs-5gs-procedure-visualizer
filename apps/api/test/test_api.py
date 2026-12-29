"""Test the endpoints with a queue and a catalog in memory."""

import hashlib
import json
from collections.abc import Iterator
from contextlib import nullcontext
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from psim_adapters.filesystem.filesystem_uploads_adapter import (
    FilesystemUploadsAdapter,
)
from psim_api import main, routes
from psim_api.application import build_application
from psim_api.services import Services
from psim_core.model import Trace
from psim_core.model.errors import (
    AccessDeniedError,
    HiddenTraceError,
    PsimError,
)
from psim_core.model.jobs import JobError, JobId, JobOutcome, JobRequest
from psim_core.model.vocabulary import JobState, Stage
from psim_core.test.catalog_samples import TRACE, TRACE_ID
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter

DATA = b"the packets"
UPLOAD = {
    "name": "trace.pcapng",
    "size": len(DATA),
    "sha256": hashlib.sha256(DATA).hexdigest(),
}
PROBE = JobRequest(stage=Stage.PROBE, trace_id=TRACE_ID)


class _World:
    def __init__(self, directory: Path) -> None:
        directory.mkdir()
        self.jobs = FakeJobsAdapter()
        self.entries = FakeCatalogEntriesAdapter()
        self.uploads = FilesystemUploadsAdapter(directory)
        services = Services(
            uploads=self.uploads,
            jobs=self.jobs,
            entries=self.entries,
            upload_limit=1000,
        )
        self.app = build_application(lambda: nullcontext(services))


@pytest.fixture
def world(tmp_path: Path) -> _World:
    return _World(tmp_path / "incoming")


@pytest.fixture
def client(world: _World) -> Iterator[TestClient]:
    with TestClient(
        world.app,
        base_url="http://test/api/v1/",
        raise_server_exceptions=False,
    ) as client:
        yield client


def _check_problem(response: Any, status: int, code: str) -> dict[str, Any]:
    assert response.status_code == status, response.text
    assert response.headers["content-type"] == "application/problem+json"
    problem: dict[str, Any] = response.json()
    assert (problem["status"], problem["code"]) == (status, code)
    assert problem["instance"] == response.request.url.path
    return problem


def _send_file(client: TestClient) -> str:
    created = client.post("uploads", json=UPLOAD)
    assert created.status_code == 201
    upload_id: str = created.json()["upload_id"]
    assert created.headers["location"].endswith(upload_id)
    for start, end in ((0, 4), (4, len(DATA))):
        part = client.patch(
            f"uploads/{upload_id}",
            content=DATA[start:end],
            headers={"Upload-Offset": str(start)},
        )
        assert part.status_code == 200
        assert part.json()["received"] == end
    assert client.get(f"uploads/{upload_id}").json()["complete"]
    return upload_id


def _build_trace(upload_id: str, trace_class: str = "lab") -> dict[str, Any]:
    return {
        "trace_class": trace_class,
        "files": [{"upload_id": upload_id, "capture_point": "core"}],
    }


def test_given_file_in_parts_when_trace_created_then_job_of_s1(
    client: TestClient, world: _World
) -> None:
    upload_id = _send_file(client)

    clocks = {"clock_offsets_ns": {"core": -750_000_000}}
    response = client.post("traces", json=_build_trace(upload_id) | clocks)

    assert response.status_code == 202
    job = response.json()
    assert response.headers["location"] == f"/api/v1/jobs/{job['job_id']}"
    assert (job["stage"], job["state"]) == ("ingest", "queued")
    request = world.jobs.retrieve(JobId(job["job_id"])).request
    assert request.ingest
    assert request.ingest.files[0].upload_id == upload_id
    assert request.ingest.clock_offsets_ns == clocks["clock_offsets_ns"]


def test_given_real_trace_when_created_then_refused_without_login(
    client: TestClient, world: _World
) -> None:
    upload_id = _send_file(client)

    response = client.post("traces", json=_build_trace(upload_id, "real"))

    _check_problem(response, 422, "input.invalid")
    assert not world.jobs.jobs


def test_given_wrong_upload_when_sent_then_problem(
    client: TestClient,
) -> None:
    unknown = f"up-{'0' * 32}"
    too_large = client.post("uploads", json={**UPLOAD, "size": 1001})
    _check_problem(too_large, 422, "input.invalid")
    path = client.post("uploads", json={**UPLOAD, "name": "../secret-value"})
    problem = _check_problem(path, 422, "request.invalid")
    assert problem["errors"] == [{"field": "body.name", "reason": "file_name"}]
    assert "secret-value" not in path.text
    _check_problem(client.get(f"uploads/{unknown}"), 404, "resource.not_found")
    _check_problem(
        client.post("traces", json=_build_trace("../x")), 422, "input.invalid"
    )
    other_clock = _build_trace(unknown) | {"clock_offsets_ns": {"ran": 5}}
    _check_problem(
        client.post("traces", json=other_clock), 422, "input.invalid"
    )
    no_file = {"trace_class": "lab", "files": []}
    _check_problem(client.post("traces", json=no_file), 422, "input.invalid")


def test_given_wrong_part_when_sent_then_problem(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    upload_id = client.post("uploads", json=UPLOAD).json()["upload_id"]
    url = f"uploads/{upload_id}"

    _check_problem(client.patch(url, content=b"x"), 422, "request.invalid")
    place = client.patch(url, content=b"x", headers={"Upload-Offset": "3"})
    _check_problem(place, 409, "resource.conflict")
    monkeypatch.setattr(routes, "PART_LIMIT", 2)
    large = client.patch(url, content=b"xxx", headers={"Upload-Offset": "0"})
    _check_problem(large, 422, "input.invalid")


def test_given_text_that_is_not_json_when_sent_then_malformed(
    client: TestClient,
) -> None:
    response = client.post(
        "traces", content=b"{", headers={"Content-Type": "application/json"}
    )

    _check_problem(response, 400, "request.malformed")


def test_given_finished_jobs_when_read_then_result_or_error(
    client: TestClient, world: _World
) -> None:
    done, failed = world.jobs.enqueue(PROBE), world.jobs.enqueue(PROBE)
    world.jobs.set_state(done, JobState.SUCCEEDED)
    world.jobs.set_state(failed, JobState.FAILED)
    world.entries.store_job_outcome(
        JobOutcome(job_id=done, result="key", next_job_id=failed)
    )
    error = JobError(code="tool.failed", detail="tshark failed")
    world.entries.store_job_outcome(JobOutcome(job_id=failed, error=error))

    good = client.get(f"jobs/{done}").json()
    bad = client.get(f"jobs/{failed}").json()

    assert (good["result"], good["next_job_id"]) == ("key", failed)
    assert good["trace_id"] == TRACE_ID
    assert bad["state"] == "failed"
    assert (bad["error"]["code"], bad["error"]["job_id"]) == (
        "tool.failed",
        failed,
    )


def test_given_job_that_tries_again_when_read_then_old_error_is_hidden(
    client: TestClient, world: _World
) -> None:
    job_id = world.jobs.enqueue(PROBE)
    error = JobError(code="storage.unavailable", detail="the disk is full")
    world.entries.store_job_outcome(JobOutcome(job_id=job_id, error=error))

    assert client.get(f"jobs/{job_id}").json()["error"] is None


def test_given_job_when_cancelled_twice_then_conflict(
    client: TestClient, world: _World
) -> None:
    job_id = world.jobs.enqueue(PROBE)

    first = client.post(f"jobs/{job_id}/cancel")
    second = client.post(f"jobs/{job_id}/cancel")

    assert first.json()["state"] == "cancelled"
    _check_problem(second, 409, "resource.conflict")
    _check_problem(client.post("jobs/9/cancel"), 404, "resource.not_found")


def test_given_trace_when_read_then_catalog_entry(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(TRACE)

    assert client.get(f"traces/{TRACE_ID}").json() == TRACE.model_dump(
        mode="json"
    )
    _check_problem(client.get("traces/none"), 404, "resource.not_found")


def test_given_missing_part_of_system_when_checked_then_unavailable(
    client: TestClient, world: _World, tmp_path: Path
) -> None:
    assert client.get("ready").json() == {"status": "ready"}

    world.jobs.worker_is_alive = False
    problem = _check_problem(client.get("ready"), 503, "storage.unavailable")
    assert problem["retryable"]
    (tmp_path / "incoming").rmdir()
    problem = _check_problem(client.get("ready"), 503, "storage.unavailable")
    assert "directory" in problem["detail"]


def test_given_unknown_path_or_fault_when_called_then_problem(
    client: TestClient, world: _World, monkeypatch: pytest.MonkeyPatch
) -> None:
    _check_problem(client.get("none"), 404, "request.not_found")

    def fail(_: JobId) -> None:
        raise ValueError("secret-value")

    monkeypatch.setattr(world.jobs, "retrieve", fail)
    response = client.get("jobs/1")
    _check_problem(response, 500, "internal.error")
    assert "secret-value" not in response.text


def test_given_file_openapi_when_compared_then_up_to_date(
    world: _World,
) -> None:
    file = Path(__file__).parents[1] / "openapi.json"

    # `make schemas` writes the file.
    assert json.loads(file.read_text(encoding="utf-8")) == world.app.openapi()


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("PSIM_DATA_DIR", ""),
        ("PSIM_DATABASE_URL", ""),
        ("PSIM_UPLOAD_MAX_GB", "0"),
        ("PSIM_UPLOAD_MAX_GB", "many"),
    ],
)
def test_given_wrong_setting_when_started_then_code_1(
    name: str,
    value: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(main, "configure_logging", lambda: None)
    monkeypatch.setenv("PSIM_DATA_DIR", "/data")
    monkeypatch.setenv("PSIM_DATABASE_URL", "postgresql://x/y")
    monkeypatch.setenv(name, value)

    assert main.run([]) == 1


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (AccessDeniedError("not allowed"), (403, "auth.forbidden")),
        (HiddenTraceError("no such trace"), (404, "resource.not_found")),
    ],
)
def test_given_refusal_when_answered_then_403_or_404(
    world: _World,
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    error: PsimError,
    expected: tuple[int, str],
) -> None:
    def refuse(_: str) -> Trace:
        raise error

    monkeypatch.setattr(world.entries, "retrieve_trace", refuse)
    _check_problem(client.get(f"traces/{TRACE_ID}"), *expected)
