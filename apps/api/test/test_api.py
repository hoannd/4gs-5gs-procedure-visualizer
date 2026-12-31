"""Test the endpoints with a queue and a catalog in memory."""

import hashlib
import json
from collections.abc import Iterator, Sequence
from contextlib import nullcontext
from datetime import datetime, timedelta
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
from psim_core.model import (
    DetectionRun,
    KeyReference,
    MessageRecord,
    TopologyMap,
    Trace,
)
from psim_core.model.access import TracePerson
from psim_core.model.artifact_paths import (
    CURRENT_FILE_PATH,
    DECODE_REPORT_FILE,
    TOPOLOGY_FILE,
    get_ingest_report_path,
    get_manifest_directory,
    get_scenario_directory,
    get_topology_draft_path,
)
from psim_core.model.audit import Caller
from psim_core.model.decode_manifest import build_key_log_scope
from psim_core.model.errors import TemporaryError
from psim_core.model.jobs import (
    ApproveDecision,
    Identity,
    JobError,
    JobId,
    JobOutcome,
    JobRequest,
    PublishDecision,
)
from psim_core.model.topology_draft import (
    NodeSuggestion,
    SuggestionState,
    TopologyDraft,
    TopologyDraftInputs,
)
from psim_core.model.trace_reports import (
    IngestedFile,
    IngestReport,
    ProbeReference,
)
from psim_core.model.uploads import DiskSpace
from psim_core.model.vocabulary import (
    JobState,
    KeyKind,
    PackStatus,
    PrivacyProfile,
    ReviewCheck,
    Role,
    Stage,
    TraceClass,
    TraceStatus,
)
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.repeated_requests import RepeatedRequests
from psim_core.policy.request_rates import (
    JOB_LIMIT,
    REQUEST_LIMIT,
    RequestRates,
)
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.publication.usecases.approve_pack_use_case import (
    ApprovalRequest,
)
from psim_core.publication.usecases.publish_pack_use_case import (
    PublicationRequest,
)
from psim_core.test.audit_samples import NOW
from psim_core.test.catalog_samples import TRACE, TRACE_ID
from psim_core.test.evidence_stages import (
    CONTENT_REV,
    CUSTODIAN,
    REVIEWER,
    EvidenceStages,
    build_approval,
    build_fake_stages,
    build_person,
)
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_content_adapter import FakeContentAdapter
from psim_core.test.fake_identities_adapter import FakeIdentitiesAdapter
from psim_core.test.fake_instances_adapter import FakeInstancesAdapter
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter
from psim_core.test.fake_messages_adapter import FakeMessagesAdapter
from psim_core.test.fake_reviewer_adapter import FakeReviewerAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.fake_timelines_adapter import FakeTimelinesAdapter
from psim_core.test.pipeline_samples import (
    PLAIN_MANIFEST,
    PROBE_INPUTS,
    PROBE_PATH,
    PROBE_REPORT,
)
from psim_core.test.signalling_samples import (
    START,
    build_decode_report,
    build_message,
    build_release,
    build_topology,
)

DATA = b"the packets"
UPLOAD = {
    "name": "trace.pcapng",
    "size": len(DATA),
    "sha256": hashlib.sha256(DATA).hexdigest(),
}
MANIFEST_ID = PLAIN_MANIFEST.manifest_id
DRAFT = TopologyDraft(
    schema_version=1,
    inputs=TopologyDraftInputs.build(
        TRACE_ID, PROBE_INPUTS.compute_key(), "7" * 12
    ),
    nodes=(
        NodeSuggestion(
            address="192.0.2.1", state=SuggestionState.NO_HINT, hints=()
        ),
    ),
    known_types=("gate", "station"),
)
INGEST_REPORT = IngestReport(
    schema_version=1,
    trace_id=TRACE_ID,
    ingest_key="6" * 12,
    user_plane_filter="user",
    files=(
        IngestedFile(
            name="trace.pcapng",
            capture_point="core",
            sha256=hashlib.sha256(DATA).hexdigest(),
            clock_offset_ns=0,
            interface_ids=(0,),
            packets=9,
            kept_packets=7,
            cut_packets=1,
        ),
    ),
)
NODES = [
    {"name": "Station", "type": "station", "addresses": ["192.0.2.1"]},
    {"name": "Gate", "type": ["gate", "store"], "addresses": ["192.0.2.3"]},
]
PROBE = JobRequest(stage=Stage.PROBE, trace_id=TRACE_ID)
PERSON = TracePerson(
    subject="custodian01",
    name="lan",
    role=Role.TRACE_CUSTODIAN,
    since=NOW,
)


def _login(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


class _World:
    def __init__(self, directory: Path, *, has_four_eyes: bool = False) -> None:
        directory.mkdir()
        self.jobs = FakeJobsAdapter()
        self.entries = FakeCatalogEntriesAdapter()
        self.artifacts = FakeArtifactsAdapter(directory.with_name("results"))
        self.index = FakeMessagesAdapter(self.artifacts)
        self.timelines = FakeTimelinesAdapter(self.artifacts)
        self.uploads = FilesystemUploadsAdapter(directory)
        self.events = FakeAuditEventsAdapter()
        # The token of a person is the name of the role.
        self.identities = FakeIdentitiesAdapter(
            {
                role.value: Identity(
                    subject=f"{role.value.removeprefix('trace_')}01",
                    roles=frozenset({role}),
                )
                for role in Role
            }
        )
        self.reviewers = FakeReviewerAdapter()
        services = Services(
            identities=self.identities,
            events=self.events,
            guard=AccessGuard(
                self.events,
                FakeTimeAdapter(NOW),
                ReviewerRule(self.reviewers, has_four_eyes),
            ),
            time=FakeTimeAdapter(NOW),
            uploads=self.uploads,
            jobs=self.jobs,
            entries=self.entries,
            artifacts=self.artifacts,
            index=self.index,
            timelines=self.timelines,
            content=FakeContentAdapter(self.artifacts),
            upload_limit=1000,
            rates=RequestRates(FakeTimeAdapter(NOW), REQUEST_LIMIT),
            repeats=RepeatedRequests(
                self.jobs, RequestRates(FakeTimeAdapter(NOW), JOB_LIMIT)
            ),
        )
        self.app = build_application(lambda: nullcontext(services))

    def add_results(
        self,
        records: Sequence[MessageRecord] | None = None,
        trace: Trace = TRACE,
    ) -> str:
        """Put the results of S2 to S6 in place, and return the instance."""
        artifacts, time = self.artifacts, FakeTimeAdapter(NOW)
        self.entries.store_trace(trace)
        self.entries.store_manifest(PLAIN_MANIFEST, "custodian01", NOW)
        self.index.store(PLAIN_MANIFEST, records or build_release())
        artifacts.store(PROBE_PATH, PROBE_REPORT.to_json())
        artifacts.store(
            get_ingest_report_path(TRACE_ID), INGEST_REPORT.to_json()
        )
        artifacts.store(
            get_topology_draft_path(
                TRACE_ID, DRAFT.inputs.probe_key, DRAFT.inputs.compute_key()
            ),
            DRAFT.to_json(),
        )
        self.entries.store_probe_reference(
            TRACE_ID,
            ProbeReference(
                probe_key=DRAFT.inputs.probe_key,
                draft_key=DRAFT.inputs.compute_key(),
            ),
        )
        place = get_manifest_directory(TRACE_ID, MANIFEST_ID)
        artifacts.store(place / TOPOLOGY_FILE, build_topology().to_json())
        artifacts.store(
            place / DECODE_REPORT_FILE, build_decode_report().to_json()
        )
        return EvidenceStages(
            index=self.index,
            timelines=self.timelines,
            instances=FakeInstancesAdapter(artifacts),
            content=FakeContentAdapter(artifacts),
            entries=self.entries,
            artifacts=artifacts,
            time=time,
        ).find_instance(MANIFEST_ID)


@pytest.fixture
def world(tmp_path: Path) -> _World:
    return _World(tmp_path / "incoming")


@pytest.fixture
def client(world: _World) -> Iterator[TestClient]:
    with TestClient(
        world.app,
        base_url="http://test/api/v1/",
        headers=_login("trace_custodian"),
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
    assert request.ingest.requester
    assert request.ingest.requester.subject == "custodian01"
    assert request.ingest.requester.origin_address == "testclient"
    assert request.ingest.clock_offsets_ns == clocks["clock_offsets_ns"]


def test_given_same_key_when_trace_sent_again_then_one_job(
    client: TestClient, world: _World
) -> None:
    upload_id = _send_file(client)
    key = {"Idempotency-Key": "same-request-twice"}
    first = client.post("traces", json=_build_trace(upload_id), headers=key)
    # S1 deletes the upload, and the client did not see the first answer.
    world.uploads.remove(upload_id)
    world.jobs.set_state(JobId(first.json()["job_id"]), JobState.SUCCEEDED)

    again = client.post("traces", json=_build_trace(upload_id), headers=key)

    assert (first.status_code, again.status_code) == (202, 202)
    assert again.json()["job_id"] == first.json()["job_id"]
    assert again.headers["location"] == first.headers["location"]
    assert len(world.jobs.jobs) == 1

    other = _build_trace(upload_id) | {"clock_offsets_ns": {"core": 5}}
    problem = client.post("traces", json=other, headers=key)
    _check_problem(problem, 422, "idempotency.key_reused")
    short = client.post(
        "traces", json=other, headers={"Idempotency-Key": "short"}
    )
    _check_problem(short, 422, "request.invalid")
    assert len(world.jobs.jobs) == 1


def test_given_too_many_requests_when_sent_then_429_with_the_wait(
    client: TestClient,
) -> None:
    for _ in range(REQUEST_LIMIT.burst):
        assert client.get("me").status_code == 200

    problem = _check_problem(client.get("me"), 429, "rate.limited")
    assert problem["retryable"]
    assert client.get("me").headers["retry-after"] == "1"
    # The limit is for one person.
    other = client.get("me", headers=_login("reviewer"))
    assert other.status_code == 200


def test_given_too_many_jobs_when_asked_then_429(
    client: TestClient, world: _World
) -> None:
    upload_id = _send_file(client)
    for _ in range(JOB_LIMIT.burst):
        sent = client.post("traces", json=_build_trace(upload_id))
        assert sent.status_code == 202

    refused = client.post("traces", json=_build_trace(upload_id))

    _check_problem(refused, 429, "rate.limited")
    assert refused.headers["retry-after"] == "2"
    assert len(world.jobs.jobs) == JOB_LIMIT.burst


def test_given_full_disk_when_trace_sent_then_507(
    client: TestClient, world: _World, monkeypatch: pytest.MonkeyPatch
) -> None:
    upload_id = _send_file(client)
    space = DiskSpace(free=99, total=1000)
    monkeypatch.setattr(world.uploads, "measure_space", lambda: space)

    for path, body in (
        ("uploads", UPLOAD),
        ("traces", _build_trace(upload_id)),
    ):
        problem = _check_problem(
            client.post(path, json=body), 507, "storage.full"
        )
        assert not problem["retryable"]
    assert not world.jobs.jobs


def test_given_real_trace_when_created_then_refused(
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
    world.entries.store_trace(TRACE)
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
    world.entries.store_trace(TRACE)
    job_id = world.jobs.enqueue(PROBE)
    error = JobError(code="storage.unavailable", detail="the disk is full")
    world.entries.store_job_outcome(JobOutcome(job_id=job_id, error=error))

    assert client.get(f"jobs/{job_id}").json()["error"] is None


def test_given_job_when_cancelled_twice_then_conflict(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(TRACE)
    job_id = world.jobs.enqueue(PROBE)

    first = client.post(f"jobs/{job_id}/cancel")
    second = client.post(f"jobs/{job_id}/cancel")

    assert first.json()["state"] == "cancelled"
    _check_problem(second, 409, "resource.conflict")
    _check_problem(client.post("jobs/9/cancel"), 404, "resource.not_found")
    assert [event.content["action"] for event in world.events.events] == [
        "cancel_job"
    ]


def test_given_trace_when_read_then_entry_and_uploader(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(TRACE)
    world.entries.store_trace_person(TRACE_ID, PERSON)

    trace = client.get(f"traces/{TRACE_ID}").json()

    assert trace.pop("people") == [
        {
            "subject": "custodian01",
            "name": "lan",
            "role": "trace_custodian",
            "since": "2026-12-29T12:00:00.120000Z",
        }
    ]
    assert trace == TRACE.model_dump(mode="json")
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
        ("PSIM_OIDC_JWKS_URL", ""),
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
    monkeypatch.setenv("PSIM_OIDC_ISSUER", "https://idp/realms/psim")
    monkeypatch.setenv("PSIM_OIDC_JWKS_URL", "https://idp/certs")
    monkeypatch.setenv(name, value)

    assert main.run([]) == 1


ENDPOINTS = [
    ("POST", "uploads"),
    ("GET", f"uploads/up-{'0' * 32}"),
    ("PATCH", f"uploads/up-{'0' * 32}"),
    ("POST", "traces"),
    ("GET", "me"),
    ("GET", "traces"),
    ("GET", f"traces/{TRACE_ID}/topology"),
    ("PUT", f"traces/{TRACE_ID}/topology"),
    ("GET", f"traces/{TRACE_ID}/manifests"),
    ("GET", f"traces/{TRACE_ID}"),
    ("GET", "jobs/1"),
    ("POST", "jobs/1/cancel"),
    ("GET", "audit"),
    ("PUT", "viewer-session"),
    ("GET", "viewer-session"),
    ("DELETE", "viewer-session"),
    ("GET", f"traces/{TRACE_ID}/probe"),
    ("POST", f"traces/{TRACE_ID}/manifests"),
    ("GET", f"manifests/{MANIFEST_ID}"),
    ("GET", f"manifests/{MANIFEST_ID}/report"),
    ("POST", f"manifests/{MANIFEST_ID}/correlations"),
    ("POST", f"manifests/{MANIFEST_ID}/detections"),
    ("GET", f"manifests/{MANIFEST_ID}/detections"),
    ("GET", f"manifests/{MANIFEST_ID}/messages/1.0"),
    ("GET", f"manifests/{MANIFEST_ID}/ues"),
    ("GET", f"manifests/{MANIFEST_ID}/instances"),
    ("GET", "ues/ue-000000000000-1/timeline"),
    ("GET", "instances/pi-000000000000-1"),
    ("GET", "evidence/ep-000000000000-1/pack.json"),
    ("POST", "instances"),
    ("POST", "instances/pi-000000000000-1/bindings"),
    ("GET", "bindingsets"),
    ("GET", "bindingsets/pi-000000000000-1@c0ffee1"),
    ("POST", "bindingsets/pi-000000000000-1@c0ffee1/submit"),
    ("POST", "bindingsets/pi-000000000000-1@c0ffee1/return"),
    ("POST", "bindingsets/pi-000000000000-1@c0ffee1/approve"),
    ("GET", "packs"),
    ("GET", "packs/ep-000000000000-1"),
    ("POST", "packs/ep-000000000000-1/publish"),
    ("POST", "packs/ep-000000000000-1/withdraw"),
    ("POST", "packs/ep-000000000000-1/default"),
]


def test_given_openapi_when_read_then_each_other_endpoint_needs_token(
    world: _World,
) -> None:
    paths = world.app.openapi()["paths"]
    is_open = [
        (method, path)
        for path, methods in paths.items()
        for method, operation in methods.items()
        if not operation.get("security")
    ]

    assert is_open == [("get", "/api/v1/ready")]
    assert sum(len(methods) for methods in paths.values()) == (
        len(ENDPOINTS) + 1
    )


@pytest.mark.parametrize(("method", "url"), ENDPOINTS)
@pytest.mark.parametrize(
    "header", ["", "Bearer", "Bearer wrong", "Basic trace_custodian"]
)
def test_given_no_valid_token_when_called_then_401(
    client: TestClient, world: _World, method: str, url: str, header: str
) -> None:
    # The body is wrong too, but a stranger gets no word about it.
    response = client.request(
        method, url, headers={"Authorization": header}, content=b"x"
    )

    _check_problem(response, 401, "auth.required")
    assert response.headers["www-authenticate"] == "Bearer"
    assert not world.events.events


def test_given_no_answer_of_oidc_server_when_called_then_503(
    client: TestClient, world: _World, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(_: str) -> Identity:
        raise TemporaryError("the OIDC server gives no answer")

    monkeypatch.setattr(world.identities, "validate", fail)

    problem = _check_problem(client.get("jobs/1"), 503, "storage.unavailable")
    assert problem["retryable"]


@pytest.mark.parametrize(
    ("method", "url", "kind", "action"),
    [
        ("POST", "uploads", "upload", "upload_trace"),
        ("GET", f"uploads/up-{'0' * 32}", "upload", "upload_trace"),
        ("PATCH", f"uploads/up-{'0' * 32}", "upload", "upload_trace"),
        ("POST", "traces", "upload", "upload_trace"),
        ("GET", "traces", "system", "list_traces"),
        ("GET", f"traces/{TRACE_ID}/topology", "trace", "run_pipeline"),
        ("PUT", f"traces/{TRACE_ID}/topology", "trace", "run_pipeline"),
        ("GET", f"traces/{TRACE_ID}/manifests", "trace", "run_pipeline"),
        ("GET", f"traces/{TRACE_ID}", "trace", "view_trace"),
        ("GET", "jobs/1", "job", "view_trace"),
        ("POST", "jobs/1/cancel", "job", "run_pipeline"),
        ("GET", "audit", "system", "read_audit_log"),
        ("GET", f"traces/{TRACE_ID}/probe", "trace", "run_pipeline"),
        ("POST", f"traces/{TRACE_ID}/manifests", "trace", "run_pipeline"),
        ("GET", f"manifests/{MANIFEST_ID}", "manifest", "run_pipeline"),
        ("GET", f"manifests/{MANIFEST_ID}/report", "manifest", "run_pipeline"),
        (
            "POST",
            f"manifests/{MANIFEST_ID}/correlations",
            "manifest",
            "run_pipeline",
        ),
        (
            "POST",
            f"manifests/{MANIFEST_ID}/detections",
            "manifest",
            "run_pipeline",
        ),
        (
            "GET",
            f"manifests/{MANIFEST_ID}/detections",
            "manifest",
            "view_trace",
        ),
        (
            "GET",
            f"manifests/{MANIFEST_ID}/messages/1.0",
            "manifest",
            "view_trace",
        ),
        ("GET", f"manifests/{MANIFEST_ID}/ues", "manifest", "view_trace"),
        ("GET", f"manifests/{MANIFEST_ID}/instances", "manifest", "view_trace"),
        ("GET", "ues/<ue>/timeline", "manifest", "view_trace"),
        ("GET", "instances/<instance>", "manifest", "view_trace"),
        ("POST", "instances", "manifest", "run_pipeline"),
        (
            "POST",
            "instances/<instance>/bindings",
            "manifest",
            "run_pipeline",
        ),
        ("GET", "bindingsets", "system", "list_traces"),
        ("GET", "bindingsets/<instance>@c0ffee1", "manifest", "view_trace"),
        (
            "POST",
            "bindingsets/<instance>@c0ffee1/submit",
            "manifest",
            "submit_review",
        ),
        (
            "POST",
            "bindingsets/<instance>@c0ffee1/return",
            "manifest",
            "return_review",
        ),
        (
            "POST",
            "bindingsets/<instance>@c0ffee1/approve",
            "manifest",
            "approve_pack",
        ),
        ("GET", "packs", "system", "list_traces"),
        ("GET", "packs/ep-000000000000-1", "pack", "list_traces"),
        ("POST", "packs/ep-000000000000-1/withdraw", "pack", "withdraw_pack"),
        ("POST", "packs/ep-000000000000-1/default", "pack", "set_default_pack"),
    ],
)
def test_given_role_without_right_when_called_then_403_and_one_event(  # noqa: PLR0913, PLR0917
    client: TestClient,
    world: _World,
    method: str,
    url: str,
    kind: str,
    action: str,
) -> None:
    instance_id = world.add_results()
    world.jobs.enqueue(PROBE)
    body = {
        "uploads": UPLOAD,
        "traces": _build_trace(f"up-{'0' * 32}"),
        f"traces/{TRACE_ID}/manifests": {"nodes": NODES},
        f"traces/{TRACE_ID}/topology": {"nodes": NODES},
        "bindingsets/<instance>@c0ffee1/return": {"comment": "step 2"},
        "bindingsets/<instance>@c0ffee1/approve": {"checks": []},
        "packs/ep-000000000000-1/withdraw": {"reason": "a wrong message"},
    }.get(url)
    ue_id = world.entries.retrieve_instance(instance_id).ue_id
    if url == "instances":
        body = {
            "ue_id": ue_id,
            "variant_key": "4g/3a",
            "t_start": START,
            "t_end": START + 1,
        }
    url = url.replace("<ue>", ue_id).replace("<instance>", instance_id)

    response = client.request(
        method,
        url,
        json=body,
        headers=_login("viewer") | {"Upload-Offset": "0"},
    )

    _check_problem(response, 403, "auth.forbidden")
    (event,) = world.events.events
    assert (
        event.content["actor"],
        event.content["result"],
        event.content["object_kind"],
        event.content["action"],
    ) == ("viewer01", "denied", kind, action)


def test_given_hidden_trace_when_read_then_same_answer_as_missing(
    client: TestClient, world: _World
) -> None:
    missing = client.get(f"traces/{TRACE_ID}").json()
    world.entries.store_trace(
        TRACE.model_copy(update={"trace_class": TraceClass.REAL})
    )
    job_id = world.jobs.enqueue(PROBE)

    hidden = client.get(f"traces/{TRACE_ID}")
    job = client.get(f"jobs/{job_id}")

    problem = _check_problem(hidden, 404, "resource.not_found")
    # The fake catalog has shorter words than the real one.
    assert problem == missing | {"detail": problem["detail"]}
    problem = _check_problem(job, 404, "resource.not_found")
    assert problem["detail"] == f"the queue has no job {job_id}"
    assert len(world.events.events) == 2
    world.entries.store_trace_person(TRACE_ID, PERSON)
    assert client.get(f"traces/{TRACE_ID}").status_code == 200


def test_given_events_when_admin_asks_then_newest_that_fit(
    client: TestClient,
) -> None:
    for token in ("viewer", "reviewer", "viewer"):
        client.post("uploads", json=UPLOAD, headers=_login(token))
    admin = _login("admin")

    viewer = client.get(
        "audit",
        params={"actor": "viewer01", "result": "denied"},
        headers=admin,
    ).json()
    page = client.get(
        "audit", params={"before": 3, "limit": 1}, headers=admin
    ).json()

    assert [event["seq"] for event in viewer] == [3, 1]
    assert [event["actor"] for event in page] == ["reviewer01"]
    assert viewer[1]["prev_hash"] is None
    wrong = client.get("audit", params={"limit": 0}, headers=admin)
    _check_problem(wrong, 422, "request.invalid")


def test_given_token_when_viewer_session_opened_then_cookie_only_for_files(
    client: TestClient,
) -> None:
    opened = client.put("viewer-session", headers=_login("viewer"))

    assert opened.status_code == 204
    cookie = opened.headers["set-cookie"]
    assert cookie.startswith("psim_viewer=viewer;")
    assert {part.strip().lower() for part in cookie.split(";")[1:]} == {
        "httponly",
        "path=/static/",
        "samesite=strict",
    }


def test_given_https_when_viewer_session_opened_then_cookie_is_secure(
    world: _World,
) -> None:
    with TestClient(world.app, base_url="https://test/api/v1/") as client:
        opened = client.put("viewer-session", headers=_login("viewer"))

    assert "; Secure" in opened.headers["set-cookie"]


@pytest.mark.parametrize("role", list(Role))
def test_given_cookie_when_proxy_asks_then_each_role_may_read(
    client: TestClient, world: _World, role: Role
) -> None:
    answer = client.get(
        "viewer-session",
        headers={"Cookie": f"psim_viewer={role.value}", "Authorization": ""},
    )

    assert answer.status_code == 204
    assert not world.events.events


def test_given_cookie_when_other_endpoint_called_then_401(
    client: TestClient,
) -> None:
    answer = client.get(
        "audit", headers={"Cookie": "psim_viewer=admin", "Authorization": ""}
    )

    _check_problem(answer, 401, "auth.required")


def test_given_person_without_role_when_session_asked_then_403_and_event(
    client: TestClient, world: _World
) -> None:
    world.identities.identities["stranger"] = Identity(
        subject="stranger01", roles=frozenset()
    )

    opened = client.put("viewer-session", headers=_login("stranger"))
    asked = client.get(
        "viewer-session", headers={"Cookie": "psim_viewer=stranger"}
    )

    for response in (opened, asked):
        _check_problem(response, 403, "auth.forbidden")
    assert "set-cookie" not in opened.headers
    assert [
        (event.content["action"], event.content["object_id"])
        for event in world.events.events
    ] == [("view_published_pack", "published_files")] * 2


def test_given_session_when_closed_then_cookie_goes_away(
    client: TestClient,
) -> None:
    closed = client.delete("viewer-session")

    assert closed.status_code == 204
    assert 'psim_viewer=""' in closed.headers["set-cookie"]
    assert "Max-Age=0" in closed.headers["set-cookie"]
    assert "Path=/static/" in closed.headers["set-cookie"]


def test_given_nodes_when_manifest_created_then_job_of_s2_and_event(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(TRACE)
    world.entries.store_trace_person(TRACE_ID, PERSON)
    key = KeyReference(
        key_id="k-1",
        kind=KeyKind.TLS_KEYLOG,
        scope=build_key_log_scope(TRACE_ID),
    )
    world.entries.store_key_reference(key)

    response = client.post(
        f"traces/{TRACE_ID}/manifests",
        json={
            "nodes": NODES,
            "key_ids": ["k-1"] * 2,
            "decode_as": ["x.port==8,a"] * 2,
        },
    )

    assert response.status_code == 202
    job = response.json()
    assert response.headers["location"] == f"/api/v1/jobs/{job['job_id']}"
    assert (job["stage"], job["trace_id"]) == ("probe", TRACE_ID)
    request = world.jobs.retrieve(JobId(job["job_id"])).request
    assert request.decipher
    topology = request.decipher.topology
    assert [node.name for node in topology.nodes] == ["Station", "Gate"]
    assert topology.trace == TRACE_ID
    assert request.decipher.key_ids == ("k-1",)
    assert request.decipher.decode_as == ("x.port==8,a",)
    assert request.decipher.requester.subject == "custodian01"
    (event,) = world.events.events
    assert (event.content["action"], event.content["object_id"]) == (
        "run_pipeline",
        TRACE_ID,
    )
    assert event.content["details"] == {
        "stage": "decipher",
        "topology_rev": topology.compute_rev(),
        "key_ids": "k-1",
    }


def test_given_wrong_manifest_when_created_then_problem_and_no_job(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(TRACE)
    world.entries.store_key_reference(
        KeyReference(
            key_id="k-2",
            kind=KeyKind.TLS_KEYLOG,
            scope=build_key_log_scope(f"sha256:{'0' * 64}"),
        )
    )
    url = f"traces/{TRACE_ID}/manifests"

    no_node = client.post(url, json={"nodes": []})
    _check_problem(no_node, 422, "input.invalid")
    # Only a person on the list of the trace may use its keys.
    with_key = {"nodes": NODES, "key_ids": ["k-2"]}
    _check_problem(client.post(url, json=with_key), 403, "auth.forbidden")
    world.entries.store_trace_person(TRACE_ID, PERSON)
    for key_id in ("k-2", "k-3"):
        body = with_key | {"key_ids": [key_id]}
        problem = _check_problem(
            client.post(url, json=body), 404, "resource.not_found"
        )
        assert problem["detail"] == f"the trace has no key {key_id}"

    assert not world.jobs.jobs


def test_given_results_when_probe_and_manifest_read_then_reports(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(TRACE)
    early = client.get(f"traces/{TRACE_ID}/probe")
    _check_problem(early, 404, "resource.not_found")
    world.entries.store_manifest(PLAIN_MANIFEST, "custodian01", NOW)
    started = client.get(f"manifests/{MANIFEST_ID}").json()
    assert (started["correlation"], started["detection"]) == (None, None)
    no_report = client.get(f"manifests/{MANIFEST_ID}/report")
    problem = _check_problem(no_report, 404, "resource.not_found")
    assert problem["detail"] == f"{MANIFEST_ID} has no Decode Report yet"
    world.add_results()

    probe = client.get(f"traces/{TRACE_ID}/probe").json()
    manifest = client.get(f"manifests/{MANIFEST_ID}").json()
    report = client.get(f"manifests/{MANIFEST_ID}/report").json()

    assert probe == {
        "ingest": INGEST_REPORT.model_dump(mode="json"),
        "report": PROBE_REPORT.model_dump(mode="json"),
        "topology_draft": DRAFT.model_dump(mode="json"),
    }
    assert manifest["manifest"] == PLAIN_MANIFEST.model_dump(mode="json")
    assert manifest["correlation"]["quality"]["contexts"] == 1
    assert manifest["detection"]["quality"]["instances"] == 1
    assert report == build_decode_report().model_dump(mode="json")


def test_given_results_when_stage_asked_again_then_job_and_event(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(TRACE)
    world.entries.store_manifest(PLAIN_MANIFEST, "custodian01", NOW)
    url = f"manifests/{MANIFEST_ID}"
    # S6 needs a result of S5.
    early = client.post(f"{url}/detections")
    _check_problem(early, 404, "resource.not_found")
    world.add_results()

    responses = [
        client.post(f"{url}/{name}") for name in ("correlations", "detections")
    ]

    assert [response.status_code for response in responses] == [202, 202]
    revision = world.entries.retrieve_current_correlation(
        MANIFEST_ID
    ).correlation_rev
    assert [
        (job.request.stage, dict(job.request.parameters))
        for job in world.jobs.jobs.values()
    ] == [
        (Stage.CORRELATE, {"manifest_id": MANIFEST_ID}),
        (Stage.DETECT, {"correlation_rev": revision}),
    ]
    assert [
        (event.content["object_id"], event.content["details"])
        for event in world.events.events
    ] == [
        (MANIFEST_ID, {"stage": "correlate"}),
        (MANIFEST_ID, {"stage": "detect"}),
    ]


@pytest.mark.parametrize(
    ("query", "count"),
    [
        ({}, 1),
        ({"identifier": "7"}, 1),
        # Only the whole value counts.
        ({"identifier": "70"}, 0),
        ({"interface": "Core"}, 1),
        ({"interface": "None"}, 0),
        ({"start": START, "end": START}, 1),
        ({"end": START - 1}, 0),
        ({"start": START + 10**9}, 0),
    ],
)
def test_given_filter_when_ues_listed_then_those_that_fit(
    client: TestClient, world: _World, query: dict[str, Any], count: int
) -> None:
    world.add_results()

    page = client.get(f"manifests/{MANIFEST_ID}/ues", params=query).json()

    assert len(page["items"]) == count
    assert page["next_cursor"] is None
    current = world.entries.retrieve_current_correlation(MANIFEST_ID)
    assert page["correlation"] == current.model_dump(mode="json")


def test_given_timeline_when_read_in_pages_then_each_message_once(
    client: TestClient, world: _World
) -> None:
    ids = [{"kind": "link", "value": "7", "scope": "Office"}]
    copy = build_message(6, "radio.Done", at=0.4, ids=ids, dup_of="5.0")
    instance_id = world.add_results([*build_release(), copy])
    url = f"ues/{world.entries.retrieve_instance(instance_id).ue_id}/timeline"

    keys: list[int] = []
    cursor: dict[str, str] = {}
    while True:
        page = client.get(url, params={"limit": 2} | cursor).json()
        keys += [item["message"]["frame"] for item in page["items"]]
        if page["next_cursor"] is None:
            break
        cursor = {"cursor": page["next_cursor"]}
    core = client.get(url, params={"interface": "Core"}).json()["items"]
    late = client.get(url, params={"start": START + 3 * 10**8}).json()["items"]
    early = client.get(url, params={"end": START}).json()["items"]

    assert keys == [1, 2, 3, 4, 5]
    assert [item["message"]["frame"] for item in core] == [2, 3]
    assert [item["message"]["frame"] for item in late] == [4, 5]
    assert [item["message"]["frame"] for item in early] == [1]
    assert core[0]["link"]
    assert core[0]["strength"] == "strong"
    wrong = client.get(url, params={"cursor": "99.0"})
    _check_problem(wrong, 422, "input.invalid")


def test_given_detection_when_instances_listed_then_order_and_proposal(
    client: TestClient, world: _World
) -> None:
    instance_id = world.add_results()
    url = f"manifests/{MANIFEST_ID}/instances"

    page = client.get(url).json()

    instance = client.get(f"instances/{instance_id}").json()
    stored = world.entries.retrieve_instance(instance_id)
    assert instance == stored.model_dump(mode="json")
    assert page["trace_id"] == TRACE_ID
    assert (page["input_kind"], page["proposed"]) == ("one_case", instance_id)
    assert page["detection"]["detection_rev"] == stored.detection_rev
    assert page["items"] == [
        {
            "instance": instance,
            "rank": 1,
            "expected_steps": None,
            "partial_messages": 0,
        }
    ]
    for query, count in (
        ({"variant": "4g/3a", "detection": stored.detection_rev}, 1),
        ({"variant": "4g/3b"}, 0),
        ({"outcome": "success"}, 1),
        ({"outcome": stored.outcome}, 1),
        ({"outcome": "failure"}, 0),
        ({"min_confidence": stored.confidence.score}, 1),
        ({"min_confidence": 1}, int(stored.confidence.score == 1)),
    ):
        found = client.get(url, params=query).json()
        assert len(found["items"]) == count, query
        # The proposal is about the whole trace.
        assert found["proposed"] == instance_id


def test_given_two_runs_when_detections_listed_then_newest_first(
    client: TestClient, world: _World
) -> None:
    world.add_results()
    first = world.entries.retrieve_current_detection(MANIFEST_ID)
    newer = DetectionRun.from_inputs(
        first.inputs.model_copy(update={"signature_rev": "9" * 12}),
        first.quality,
    )
    world.entries.store_detection(newer, [], NOW + timedelta(hours=1))

    url = f"manifests/{MANIFEST_ID}/detections"
    items = client.get(url).json()["items"]

    assert [
        (item["detection_rev"], item["is_current"], item["variants"])
        for item in items
    ] == [
        (newer.detection_rev, True, {}),
        (first.detection_rev, False, {"4g/3a": 1}),
    ]
    assert items[0]["signature_rev"] == "9" * 12
    assert datetime.fromisoformat(items[0]["detected_at"]) == (
        NOW + timedelta(hours=1)
    )


def test_given_other_run_when_results_listed_then_not_found(
    client: TestClient, world: _World
) -> None:
    world.add_results()
    other = PLAIN_MANIFEST.from_inputs(
        PLAIN_MANIFEST.inputs.model_copy(update={"adapter_rev": "8" * 12})
    )
    world.entries.store_manifest(other, "custodian01", NOW)
    correlation = world.entries.retrieve_current_correlation(MANIFEST_ID)
    detection = world.entries.retrieve_current_detection(MANIFEST_ID)

    for name, query in (
        ("ues", {}),
        ("ues", {"correlation": correlation.correlation_rev}),
        ("ues", {"correlation": "cr-none"}),
        ("instances", {}),
        ("instances", {"detection": detection.detection_rev}),
        ("instances", {"detection": "dt-none"}),
    ):
        response = client.get(
            f"manifests/{other.manifest_id}/{name}", params=query
        )
        _check_problem(response, 404, "resource.not_found")


def test_given_hidden_trace_when_results_read_then_same_words_as_missing(
    client: TestClient, world: _World
) -> None:
    real = TRACE.model_copy(update={"trace_class": TraceClass.REAL})
    instance_id = world.add_results(trace=real)
    ue_id = world.entries.retrieve_instance(instance_id).ue_id
    revision, _, _ = ue_id.rpartition("-")

    for hidden, missing in (
        ("manifests/{}", (MANIFEST_ID, "mf-none")),
        ("manifests/{}/report", (MANIFEST_ID, "mf-none")),
        ("manifests/{}/detections", (MANIFEST_ID, "mf-none")),
        ("manifests/{}/messages/1.0", (MANIFEST_ID, "mf-none")),
        ("manifests/{}/ues", (MANIFEST_ID, "mf-none")),
        ("manifests/{}/instances", (MANIFEST_ID, "mf-none")),
        ("instances/{}", (instance_id, "pi-none")),
        ("ues/{}/timeline", (ue_id, f"{revision}-9")),
        ("ues/{}/timeline", (ue_id, "none")),
    ):
        details = []
        for identifier in missing:
            response = client.get(hidden.format(identifier))
            problem = _check_problem(response, 404, "resource.not_found")
            details.append(problem["detail"].replace(identifier, "<id>"))
        assert details[0] == details[1]


def test_given_token_when_person_asked_then_roles(client: TestClient) -> None:
    person = client.get("me").json()

    assert person == {
        "subject": "custodian01",
        "name": None,
        "roles": ["trace_custodian"],
    }


def test_given_traces_when_listed_then_newest_first_and_no_hidden_one(
    client: TestClient, world: _World
) -> None:
    ids = [f"sha256:{digit * 64}" for digit in "123"]
    old, new, hidden = (
        TRACE.model_copy(update={"trace_id": trace_id}) for trace_id in ids
    )
    real = {"trace_class": TraceClass.REAL}
    # Nobody sent this one through the API.
    world.entries.store_trace(TRACE)
    for trace, hours in ((old, 1), (new, 2)):
        world.entries.store_trace(trace)
        world.entries.store_trace_person(
            trace.trace_id,
            PERSON.model_copy(update={"since": NOW + timedelta(hours=hours)}),
        )
    world.entries.store_trace(hidden.model_copy(update=real))

    page = client.get("traces", params={"limit": 2}).json()
    rest = client.get("traces", params={"cursor": page["next_cursor"]}).json()

    assert [item["trace_id"] for item in page["items"]] == [ids[1], ids[0]]
    assert page["items"][0]["people"][0]["name"] == "lan"
    assert [item["trace_id"] for item in rest["items"]] == [TRACE_ID]
    assert rest["next_cursor"] is None
    # To leave a trace out is no refusal.
    assert not world.events.events
    world.entries.store_trace_person(ids[2], PERSON)
    listed = client.get("traces").json()["items"]
    assert ids[2] in [item["trace_id"] for item in listed]


def test_given_nodes_when_topology_saved_then_it_returns_and_event(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(TRACE)
    url = f"traces/{TRACE_ID}/topology"
    assert client.get(url).json() == {"saved": None}

    first = client.put(url, json={"nodes": NODES})
    second = client.put(url, json={"nodes": NODES[:1]})

    assert (first.status_code, second.status_code) == (200, 200)
    saved = client.get(url).json()["saved"]
    assert saved == second.json()["saved"]
    assert [node["name"] for node in saved["topology"]["nodes"]] == ["Station"]
    assert saved["saved_by"] == "custodian01"
    assert not world.jobs.jobs
    event = world.events.events[-1].content
    assert (event["action"], event["object_id"], event["details"]) == (
        "save_topology",
        TRACE_ID,
        {
            "topology_rev": TopologyMap.from_document(
                saved["topology"]
            ).compute_rev()
        },
    )


def test_given_deleted_trace_when_worked_on_then_conflict(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(
        TRACE.model_copy(update={"status": TraceStatus.PURGED})
    )

    for problem in (
        client.put(f"traces/{TRACE_ID}/topology", json={"nodes": NODES}),
        client.post(f"traces/{TRACE_ID}/manifests", json={"nodes": NODES}),
    ):
        _check_problem(problem, 409, "resource.conflict")
    assert not world.events.events
    assert not world.jobs.jobs


def test_given_wrong_nodes_when_sent_then_problem_and_nothing_changes(
    client: TestClient, world: _World
) -> None:
    world.entries.store_trace(TRACE)
    url = f"traces/{TRACE_ID}/topology"
    twice = [NODES[0], NODES[1] | {"addresses": NODES[0]["addresses"]}]

    for nodes in ([], [NODES[0] | {"type": "No Type"}], twice):
        for problem in (
            client.put(url, json={"nodes": nodes}),
            client.post(f"traces/{TRACE_ID}/manifests", json={"nodes": nodes}),
        ):
            _check_problem(problem, 422, "input.invalid")
    missing = client.put("traces/none/topology", json={"nodes": NODES})
    _check_problem(missing, 422, "input.invalid")
    other = f"traces/sha256:{'0' * 64}/topology"
    problem = client.put(other, json={"nodes": NODES})
    _check_problem(problem, 404, "resource.not_found")

    assert client.get(url).json() == {"saved": None}
    assert not world.events.events
    assert not world.jobs.jobs


def test_given_manifests_when_listed_then_newest_first_with_results(
    client: TestClient, world: _World
) -> None:
    world.add_results()
    other = PLAIN_MANIFEST.from_inputs(
        PLAIN_MANIFEST.inputs.model_copy(update={"topology_rev": "8" * 12})
    )
    world.entries.store_manifest(other, "custodian02", NOW + timedelta(hours=1))

    page = client.get(f"traces/{TRACE_ID}/manifests").json()

    assert page["next_cursor"] is None
    new, old = page["items"]
    assert (new["manifest_id"], new["created_by"], new["topology_rev"]) == (
        other.manifest_id,
        "custodian02",
        "8" * 12,
    )
    for name in ("deciphered", "ciphered", "detection_rev", "signature_rev"):
        assert new[name] is None
    assert new["variants"] == {}
    report = build_decode_report()
    assert old["manifest_id"] == MANIFEST_ID
    assert (old["deciphered"], old["ciphered"]) == (
        sum(nas.deciphered for nas in report.nas),
        sum(nas.ciphered for nas in report.nas),
    )
    detection = world.entries.retrieve_current_detection(MANIFEST_ID)
    assert old["detection_rev"] == detection.detection_rev
    assert old["variants"] == {"4g/3a": 1}


def test_given_raw_pack_when_opened_then_needs_permission_and_no_cache(
    client: TestClient, world: _World, tmp_path: Path
) -> None:
    stages = build_fake_stages(tmp_path, world.artifacts, world.entries)
    instance_id = stages.prepare_pack(MANIFEST_ID)
    stages.submit.execute(instance_id, CONTENT_REV, CUSTODIAN)
    person = Identity(
        subject="reviewer01",
        roles=frozenset({Role.REVIEWER}),
        raw_permission=True,
    )
    pack_id = stages.approve.execute(
        build_approval(
            instance_id,
            privacy_profile=PrivacyProfile.RAW,
            raw_reason="the lab needs the real numbers",
        ),
        REVIEWER.model_copy(update={"identity": person}),
    ).identifier
    url = f"evidence/{pack_id}/pack.json"
    reviewer = _login("reviewer")

    _check_problem(client.get(url, headers=reviewer), 403, "auth.forbidden")
    world.identities.identities["reviewer"] = person
    response = client.get(url, headers=reviewer)

    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json()["privacy_profile"] == "raw"
    (first, *_) = response.json()["files"]
    detail = client.get(f"evidence/{pack_id}/{first['path']}", headers=reviewer)
    assert detail.status_code == 200
    _check_problem(
        client.get(f"evidence/{pack_id}/none.json", headers=reviewer),
        404,
        "resource.not_found",
    )


APPROVAL = {"checks": [check.value for check in ReviewCheck]}


class _Review:
    """Bindings that wait for the reviewer, and a worker for their jobs."""

    def __init__(self, world: _World, directory: Path) -> None:
        self.jobs = world.jobs
        self.stages = build_fake_stages(
            directory, world.artifacts, world.entries
        )
        self.stages.events = world.events
        self.stages.index, self.stages.timelines = world.index, world.timelines
        world.index.store(PLAIN_MANIFEST, build_release())
        self.stages.reviewers = world.reviewers
        self.instance_id = self.stages.prepare_pack(MANIFEST_ID)
        self.url = f"bindingsets/{self.instance_id}@{CONTENT_REV}"

    def run(self, response: Any) -> str:
        """Do the job of an answer as the worker does it."""
        assert response.status_code == 202, response.text
        job = response.json()
        assert response.headers["location"].endswith(f"jobs/{job['job_id']}")
        assert job["stage"] == "publish"
        request = self.jobs.retrieve(JobId(job["job_id"])).request
        assert request.decision
        assert request.trace_id == TRACE_ID
        caller = Caller.from_requester(request.decision.requester)
        match request.decision.decision:
            case ApproveDecision() as decision:
                return self.stages.approve.execute(
                    ApprovalRequest.from_decision(self.instance_id, decision),
                    caller,
                ).identifier
            case PublishDecision() as decision:
                return self.stages.publish.execute(
                    PublicationRequest.from_decision(decision), caller
                ).identifier
            case other:
                raise AssertionError(other)


def _build_reviewer() -> Caller:
    return build_person("reviewer01", Role.REVIEWER)


@pytest.fixture
def review(world: _World, tmp_path: Path) -> _Review:
    return _Review(world, tmp_path)


def test_given_instance_when_bound_then_job_of_s7_with_the_active_content(
    client: TestClient, world: _World, review: _Review
) -> None:
    url = f"instances/{review.instance_id}/bindings"

    _check_problem(client.post(url), 422, "input.invalid")
    named = client.post(url, json={"content_rev": CONTENT_REV})
    pointer = {
        "schema_version": 1,
        "content_rev": CONTENT_REV,
        "evidence_version": 1,
        "min_app_version": "0.1.0",
    }
    world.artifacts.store(CURRENT_FILE_PATH, json.dumps(pointer).encode())
    active = client.post(url)

    for response in (named, active):
        assert response.status_code == 202, response.text
        request = world.jobs.retrieve(JobId(response.json()["job_id"])).request
        assert (request.stage, request.instance_id, request.parameters) == (
            Stage.BIND,
            review.instance_id,
            {"content_rev": CONTENT_REV},
        )
    _check_problem(
        client.post(url, json={"content_rev": "0ther"}),
        404,
        "resource.not_found",
    )
    _check_problem(
        client.post(url, json={"content_rev": "../x"}), 422, "request.invalid"
    )
    assert [event.content["details"] for event in world.events.events] == [
        {"stage": "bind", "content_rev": CONTENT_REV}
    ] * 2


def test_given_bindings_when_sent_then_reviewer_finds_them(
    client: TestClient, review: _Review
) -> None:
    reviewer = _login("reviewer")

    draft = client.get(review.url).json()
    sent = client.post(f"{review.url}/submit").json()

    assert draft["review"] is None
    assert (draft["trace_id"], draft["manifest_id"]) == (TRACE_ID, MANIFEST_ID)
    assert draft["bindings"]
    assert {item["review_status"] for item in draft["bindings"]} == {"draft"}
    assert sent["review"]["state"] == "submitted"
    page = client.get("bindingsets", headers=reviewer).json()
    (line,) = page["items"]
    assert (
        line["binding_set_id"],
        line["trace_id"],
        line["variant_key"],
        line["review"]["prepared_by"]["subject"],
        line["steps_to_confirm"],
    ) == (
        f"{review.instance_id}@{CONTENT_REV}",
        TRACE_ID,
        "4g/3a",
        "custodian01",
        len(draft["steps_to_confirm"]),
    )
    returned = client.get(
        "bindingsets", params={"state": "returned"}, headers=reviewer
    )
    assert returned.json()["items"] == []
    _check_problem(client.get("bindingsets/x"), 404, "resource.not_found")


def test_given_bound_message_when_read_then_detail_that_no_cache_keeps(
    client: TestClient, review: _Review
) -> None:
    bindings = client.get(review.url).json()["bindings"]
    key = next(key for item in bindings for key in item["message_keys"])
    url = f"manifests/{MANIFEST_ID}/messages"

    response = client.get(f"{url}/{key}")

    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    assert response.json()["key"] == key
    _check_problem(client.get(f"{url}/999.0"), 404, "resource.not_found")
    _check_problem(client.get(f"{url}/..%2Fx"), 404, "request.not_found")
    _check_problem(client.get(f"{url}/x"), 422, "request.invalid")


def test_given_approved_pack_when_opened_then_reviewer_sees_it_first(
    client: TestClient, world: _World, review: _Review
) -> None:
    reviewer = _login("reviewer")
    client.post(f"{review.url}/submit")
    pack_id = review.run(
        client.post(f"{review.url}/approve", json=APPROVAL, headers=reviewer)
    )
    events = len(world.events.events)

    line = client.get(f"packs/{pack_id}", headers=reviewer).json()
    file = client.get(f"evidence/{pack_id}/pack.json", headers=reviewer)

    assert (line["pack"]["status"], line["variant_key"], line["outcome"]) == (
        "approved",
        "4g/3a",
        "success::normal",
    )
    assert file.json()["privacy_profile"] == "pseudonymized"
    # The pack has no real value, so the audit log does not grow.
    assert len(world.events.events) == events
    _check_problem(
        client.get(f"evidence/{pack_id}/pack.json", headers=_login("viewer")),
        403,
        "auth.forbidden",
    )


def test_given_approval_when_jobs_run_then_pack_is_published(
    client: TestClient, review: _Review
) -> None:
    reviewer = _login("reviewer")
    client.post(f"{review.url}/submit")

    pack_id = review.run(
        client.post(f"{review.url}/approve", json=APPROVAL, headers=reviewer)
    )
    approved = client.get("packs", headers=reviewer).json()["items"]
    url = f"packs/{pack_id}"
    early = client.post(f"{url}/default", headers=reviewer)
    review.run(
        client.post(
            f"{url}/publish", json={"label": "lab run"}, headers=reviewer
        )
    )

    _check_problem(early, 404, "resource.not_found")
    assert [
        (item["pack"]["status"], item["label"], item["is_default"])
        for item in approved
    ] == [("approved", None, False)]
    (line,) = client.get("packs", headers=reviewer).json()["items"]
    assert (line["pack"]["pack_id"], line["trace_id"]) == (pack_id, TRACE_ID)
    assert (line["pack"]["status"], line["label"], line["is_default"]) == (
        "published",
        "lab run",
        True,
    )
    assert client.get(url, headers=reviewer).json() == line
    for name in ("default", "withdraw"):
        body = {"reason": "a wrong message"} if name == "withdraw" else None
        response = client.post(f"{url}/{name}", json=body, headers=reviewer)
        assert response.status_code == 202, response.text
    empty = client.get("packs", params={"status": "withdrawn"})
    assert empty.json()["items"] == []
    _check_problem(
        client.post(f"{review.url}/submit"), 409, "state.not_allowed"
    )


def test_given_purged_trace_when_pack_withdrawn_then_job_has_the_trace(
    client: TestClient, world: _World, review: _Review
) -> None:
    reviewer = _login("reviewer")
    client.post(f"{review.url}/submit")
    pack_id = review.run(
        client.post(f"{review.url}/approve", json=APPROVAL, headers=reviewer)
    )
    review.run(client.post(f"packs/{pack_id}/publish", headers=reviewer))
    world.entries.purge_trace(TRACE_ID, [world.entries.retrieve_pack(pack_id)])

    response = client.post(
        f"packs/{pack_id}/withdraw",
        json={"reason": "a wrong message"},
        headers=reviewer,
    )

    assert response.status_code == 202, response.text
    assert response.json()["trace_id"] == TRACE_ID


def test_given_wrong_decision_when_sent_then_problem_and_no_job(
    client: TestClient, world: _World, review: _Review
) -> None:
    reviewer = _login("reviewer")
    approve = f"{review.url}/approve"

    def send(url: str, body: dict[str, Any], status: int, code: str) -> str:
        response = client.post(url, json=body, headers=reviewer)
        return str(_check_problem(response, status, code)["detail"])

    send(approve, APPROVAL, 409, "state.not_allowed")
    send(f"{review.url}/return", {"comment": "x"}, 409, "state.not_allowed")
    client.post(f"{review.url}/submit")
    send(f"{review.url}/return", {"comment": " "}, 422, "input.invalid")
    send(approve, {"checks": ["variant"]}, 422, "input.invalid")
    send(
        approve,
        APPROVAL | {"confirmed_steps": ["4g/3a/main/none"]},
        422,
        "input.invalid",
    )
    raw = APPROVAL | {"privacy_profile": "raw"}
    send(approve, raw, 422, "input.invalid")
    send(approve, raw | {"raw_reason": "a test"}, 403, "auth.forbidden")
    pack_id = review.stages.approve.execute(
        build_approval(review.instance_id), _build_reviewer()
    ).identifier
    for label in ("", "number 0123456789"):
        send(f"packs/{pack_id}/publish", {"label": label}, 422, "input.invalid")
    send(f"packs/{pack_id}/withdraw", {"reason": ""}, 422, "input.invalid")
    missing = "packs/ep-000000000000-9"
    for name in ("publish", "withdraw"):
        send(
            f"{missing}/{name}",
            {"reason": "x"} if name == "withdraw" else {},
            404,
            "resource.not_found",
        )
    world.entries.store_pack_status(pack_id, PackStatus.WITHDRAWN)
    send(f"packs/{pack_id}/publish", {}, 409, "state.not_allowed")
    assert not world.jobs.jobs


def test_given_two_people_rule_when_one_person_approves_then_refused(
    tmp_path: Path,
) -> None:
    world = _World(tmp_path / "incoming", has_four_eyes=True)
    review = _Review(world, tmp_path)
    world.identities.identities["trace_custodian"] = Identity(
        subject="custodian01",
        roles=frozenset({Role.TRACE_CUSTODIAN, Role.REVIEWER}),
    )
    with TestClient(
        world.app,
        base_url="http://test/api/v1/",
        headers=_login("trace_custodian"),
    ) as client:
        client.post(f"{review.url}/submit")

        response = client.post(f"{review.url}/approve", json=APPROVAL)

    _check_problem(response, 403, "review.same_person")
    assert not world.jobs.jobs


def test_given_decision_in_queue_when_cancelled_then_only_by_reviewer(
    client: TestClient, review: _Review
) -> None:
    reviewer = _login("reviewer")
    client.post(f"{review.url}/submit")
    job = client.post(
        f"{review.url}/approve", json=APPROVAL, headers=reviewer
    ).json()
    url = f"jobs/{job['job_id']}/cancel"

    _check_problem(client.post(url), 403, "auth.forbidden")
    assert client.post(url, headers=reviewer).json()["state"] == "cancelled"


@pytest.mark.parametrize(
    ("code", "status"),
    [
        ("input.invalid", 422),
        ("state.not_allowed", 409),
        ("resource.conflict", 409),
        ("resource.not_found", 404),
        ("auth.forbidden", 403),
        ("review.same_person", 403),
        ("storage.unavailable", 503),
        ("tool.failed", 500),
    ],
)
def test_given_error_of_job_when_read_then_status_of_the_kind(
    client: TestClient, world: _World, code: str, status: int
) -> None:
    world.entries.store_trace(TRACE)
    job_id = world.jobs.enqueue(PROBE)
    world.jobs.set_state(job_id, JobState.FAILED)
    world.entries.store_job_outcome(
        JobOutcome(job_id=job_id, error=JobError(code=code, detail="x"))
    )

    assert client.get(f"jobs/{job_id}").json()["error"]["status"] == status


def test_given_time_of_ue_when_instance_added_then_it_can_be_bound(
    client: TestClient, world: _World, review: _Review
) -> None:
    detected = world.entries.retrieve_instance(review.instance_id)
    body = {
        "ue_id": detected.ue_id,
        "variant_key": "4g/3b",
        "t_start": detected.t_start,
        "t_end": detected.t_end,
        "content_rev": CONTENT_REV,
    }

    first = client.post("instances", json=body)
    second = client.post("instances", json=body)

    assert first.status_code == 201, first.text
    created = first.json()
    run = detected.detection_rev.removeprefix("dt-")
    assert created["instance_id"] == f"pi-{run}-m1"
    assert first.headers["location"].endswith(created["instance_id"])
    assert (created["origin"], created["outcome"], created["closed_by"]) == (
        "manual",
        "success::normal",
        None,
    )
    assert created["coverage"]["present"]
    assert second.json()["instance_id"] == f"pi-{run}-m2"
    page = client.get(f"manifests/{MANIFEST_ID}/instances").json()
    assert len(page["items"]) == 3
    # The instances of a person do not change what S6 says about the trace.
    assert (page["input_kind"], page["proposed"]) == (
        "one_case",
        review.instance_id,
    )
    review.stages.bind.execute(created["instance_id"], CONTENT_REV)
    assert world.entries.retrieve_bindings(created["instance_id"], CONTENT_REV)


def test_given_variant_without_signature_when_instance_added_then_no_packet(
    client: TestClient, world: _World, review: _Review
) -> None:
    detected = world.entries.retrieve_instance(review.instance_id)
    directory = get_scenario_directory(CONTENT_REV)
    scenario = json.loads(world.artifacts.retrieve(directory / "4g/3b.json"))
    del scenario["signature"]
    for step in scenario["screens"][0]["steps"]:
        if step["kind"] == "message":
            step["observable"] = False
            step.pop("match", None)
    world.artifacts.store(
        directory / "4g/7a.json",
        json.dumps(scenario | {"variant": "4g/7a"}).encode(),
    )

    response = client.post(
        "instances",
        json={
            "ue_id": detected.ue_id,
            "variant_key": "4g/7a",
            "t_start": detected.t_start,
            "t_end": detected.t_end,
            "content_rev": CONTENT_REV,
        },
    )

    assert response.status_code == 201, response.text
    instance_id = response.json()["instance_id"]
    review.stages.bind.execute(instance_id, CONTENT_REV)
    bindings = world.entries.retrieve_bindings(instance_id, CONTENT_REV)
    assert {item.state for item in bindings} == {"NO_PACKET"}


def test_given_wrong_time_or_ue_when_instance_added_then_problem(
    client: TestClient, world: _World, review: _Review
) -> None:
    ue_id = world.entries.retrieve_instance(review.instance_id).ue_id
    body = {
        "ue_id": ue_id,
        "variant_key": "4g/3a",
        "t_start": 1,
        "t_end": 2,
        "content_rev": CONTENT_REV,
    }

    for change, status, code in (
        ({}, 422, "input.invalid"),
        ({"t_end": 0}, 422, "request.invalid"),
        ({"outcome": "good"}, 422, "request.invalid"),
        ({"variant_key": "4g/2c"}, 404, "resource.not_found"),
        ({"ue_id": "ue-000000000000-1"}, 404, "resource.not_found"),
    ):
        response = client.post("instances", json=body | change)
        _check_problem(response, status, code)
