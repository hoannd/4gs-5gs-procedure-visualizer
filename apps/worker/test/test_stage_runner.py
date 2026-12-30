"""Test the job handler with the real use cases of S1 and S2."""

import hashlib
from collections.abc import Sequence
from contextlib import AbstractContextManager, nullcontext
from pathlib import Path

import pytest

from psim_adapters.filesystem.filesystem_uploads_adapter import (
    FilesystemUploadsAdapter,
)
from psim_core.correlation.usecases.correlate_messages_use_case import (
    CorrelateMessagesUseCase,
)
from psim_core.decoding.usecases.build_decode_inputs_use_case import (
    BuildDecodeInputsUseCase,
    ManifestSetup,
)
from psim_core.decoding.usecases.decipher_trace_use_case import (
    DecipherTraceUseCase,
)
from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.decoding.usecases.run_detail_pass_use_case import (
    RunDetailPassUseCase,
)
from psim_core.decoding.usecases.run_index_pass_use_case import (
    RunIndexPassUseCase,
)
from psim_core.detection.usecases.detect_procedures_use_case import (
    DetectProceduresUseCase,
)
from psim_core.intake.usecases.ingest_trace_use_case import IngestTraceUseCase
from psim_core.intake.usecases.record_uploader_use_case import (
    RecordUploaderUseCase,
)
from psim_core.model.artifact_paths import (
    DECODE_REPORT_FILE,
    get_manifest_directory,
    get_message_detail_path,
)
from psim_core.model.errors import TemporaryError, ToolError
from psim_core.model.identifiers import CapturedFrame
from psim_core.model.jobs import (
    DecipherRequest,
    IngestRequest,
    JobId,
    JobOutcome,
    JobRequest,
    Requester,
    UploadReference,
)
from psim_core.model.uploads import UploadRequest
from psim_core.model.vocabulary import (
    ActorMethod,
    Role,
    Stage,
    TraceClass,
    TraceStatus,
)
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.test.catalog_entries_contract import (
    INSTANCE,
    INSTANCE_ID,
    store_instance,
)
from psim_core.test.catalog_samples import (
    CREATED_AT,
    MANIFEST_ID,
    TRACE,
    TRACE_ID,
    build_binding,
)
from psim_core.test.evidence_stages import LINK_RULES, SIGNATURES
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_captures_adapter import FakeCapturesAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_derived_traces_adapter import (
    FakeDerivedTracesAdapter,
)
from psim_core.test.fake_instances_adapter import FakeInstancesAdapter
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter
from psim_core.test.fake_keys_adapter import FakeKeysAdapter
from psim_core.test.fake_message_details_adapter import (
    FakeMessageDetailsAdapter,
)
from psim_core.test.fake_message_records_adapter import (
    FakeMessageRecordsAdapter,
)
from psim_core.test.fake_messages_adapter import FakeMessagesAdapter
from psim_core.test.fake_probe_frames_adapter import FakeProbeFramesAdapter
from psim_core.test.fake_reviewer_adapter import FakeReviewerAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.fake_timelines_adapter import FakeTimelinesAdapter
from psim_core.test.fake_traces_adapter import FakeTracesAdapter
from psim_core.test.pipeline_samples import INPUTS
from psim_core.test.probe_samples import NODE_RULES, RULES
from psim_core.test.signalling_samples import build_release, build_topology
from psim_worker.stage_runner import (
    StageFactories,
    StageFailedError,
    StageRunner,
)

NAME = "a.pcap"
DATA = b"a file"
JOB = JobId(41)
REQUESTER = Requester(
    subject="custodian01",
    name="lan",
    role=Role.TRACE_CUSTODIAN,
    method=ActorMethod.OIDC,
    origin_address="192.0.2.7",
    session_id="s-1",
)


class _KeepingTraces(FakeTracesAdapter):
    """Give a file that is still there after the merge."""

    def __init__(self, file: Path) -> None:
        super().__init__()
        self._file = file

    def retrieve(self, trace_id: str) -> Path:
        super().retrieve(trace_id)
        return self._file


class _World:
    def __init__(self, directory: Path) -> None:
        self.uploads = FilesystemUploadsAdapter(directory / "incoming")
        self.jobs = FakeJobsAdapter()
        self.events = FakeAuditEventsAdapter()
        time = FakeTimeAdapter(CREATED_AT)
        self.entries = FakeCatalogEntriesAdapter()
        self.failure: Exception | None = None
        file = directory / "merged.pcapng"
        file.write_bytes(b"merged")
        traces = _KeepingTraces(file)
        self.artifacts = artifacts = FakeArtifactsAdapter(directory)
        self._ingest = IngestTraceUseCase(
            FakeCapturesAdapter(
                directory, {NAME: [CapturedFrame(1, 0, 1, 1, b"a")]}
            ),
            traces,
            self.entries,
            artifacts,
            RULES.user_plane,
            message_fields=("tunnel.number",),
        )
        self._probe = ProbeTraceUseCase(
            FakeProbeFramesAdapter([]),
            traces,
            artifacts,
            FakeKeysAdapter(),
            RULES,
            NODE_RULES,
            INPUTS.tools.wireshark,
        )
        self._traces, self._file = traces, file
        self.decode_as: Sequence[str] = ()
        recorder = RunRecorder(artifacts, time, "image")
        self._decode_inputs = BuildDecodeInputsUseCase(
            self.entries,
            artifacts,
            RULES,
            ManifestSetup(
                wireshark=INPUTS.tools.wireshark,
                profile=INPUTS.profile,
                user_plane_filter=INPUTS.user_plane_filter,
                adapter_rev=INPUTS.adapter_rev,
                free_port_rules={},
            ),
        )
        self._decipher = DecipherTraceUseCase(
            FakeProbeFramesAdapter([]),
            FakeDerivedTracesAdapter(),
            traces,
            self.entries,
            artifacts,
            time,
            recorder,
            RULES,
        )
        index = FakeMessagesAdapter(artifacts)
        self._index = RunIndexPassUseCase(
            FakeMessageRecordsAdapter(build_release()),
            index,
            self.entries,
            artifacts,
            recorder,
        )
        timelines = FakeTimelinesAdapter(artifacts)
        self._correlate = CorrelateMessagesUseCase(
            index, timelines, self.entries, artifacts, recorder, LINK_RULES
        )
        self._detect = DetectProceduresUseCase(
            index,
            timelines,
            FakeInstancesAdapter(artifacts),
            self.entries,
            artifacts,
            recorder,
            SIGNATURES,
        )
        self._detail = RunDetailPassUseCase(
            FakeMessageDetailsAdapter(), self.entries, artifacts
        )
        self.runner = StageRunner(
            self.uploads,
            self.jobs,
            self.entries,
            RecordUploaderUseCase(
                self.entries,
                AccessGuard(
                    self.events, time, ReviewerRule(FakeReviewerAdapter())
                ),
                time,
            ),
            StageFactories(
                open_ingest=lambda: nullcontext(self._ingest),
                build_probe=self._build_probe,
                open_decode_inputs=self._open_decode_inputs,
                open_decipher=lambda: nullcontext(self._decipher),
                open_index=lambda: nullcontext(self._index),
                open_correlate=lambda: nullcontext(self._correlate),
                open_detect=lambda: nullcontext(self._detect),
                open_detail=lambda: nullcontext(self._detail),
            ),
        )

    def _build_probe(self) -> ProbeTraceUseCase:
        if self.failure:
            raise self.failure
        return self._probe

    def _open_decode_inputs(
        self, decode_as: Sequence[str]
    ) -> AbstractContextManager[BuildDecodeInputsUseCase]:
        self.decode_as = decode_as
        return nullcontext(self._decode_inputs)

    def add_trace(self) -> None:
        self.entries.store_trace(TRACE)
        self._traces.store(TRACE_ID, self._file, [])

    def queue_decipher(self) -> JobId:
        return self.jobs.enqueue(
            JobRequest(
                stage=Stage.PROBE,
                trace_id=TRACE_ID,
                decipher=DecipherRequest(
                    topology=build_topology(),
                    decode_as=("x.port==8,a",),
                    requester=REQUESTER,
                ),
            )
        )

    def run_chain(self, job_id: JobId) -> list[tuple[JobRequest, JobOutcome]]:
        """Run a job and the jobs that follow it."""
        outcomes = []
        following: JobId | None = job_id
        while following:
            request = self.jobs.retrieve(following).request
            self.runner.execute(following, request)
            outcome = self.entries.retrieve_job_outcome(following)
            outcomes.append((request, outcome))
            following = outcome.next_job_id
        return outcomes

    def upload(self) -> JobRequest:
        sha256 = hashlib.sha256(DATA).hexdigest()
        upload = self.uploads.create(
            UploadRequest(name=NAME, size=len(DATA), sha256=sha256)
        )
        self.uploads.append(upload.upload_id, 0, DATA)
        file = UploadReference(upload_id=upload.upload_id, capture_point="core")
        return JobRequest(
            stage=Stage.INGEST,
            ingest=IngestRequest(trace_class=TraceClass.LAB, files=(file,)),
        )


@pytest.fixture
def world(tmp_path: Path) -> _World:
    return _World(tmp_path)


def test_given_uploads_when_run_then_s2_is_next_and_uploads_are_gone(
    world: _World, tmp_path: Path
) -> None:
    world.runner.execute(JOB, world.upload())

    outcome = world.entries.retrieve_job_outcome(JOB)
    assert outcome.result
    assert world.entries.retrieve_trace(outcome.result).frame_count == 1
    assert not list((tmp_path / "incoming").iterdir())
    assert outcome.next_job_id
    probe = world.jobs.retrieve(outcome.next_job_id).request
    assert (probe.stage, probe.trace_id) == (Stage.PROBE, outcome.result)

    world.runner.execute(outcome.next_job_id, probe)

    last = world.entries.retrieve_job_outcome(outcome.next_job_id)
    assert last.result
    assert last.next_job_id is None


def test_given_person_behind_upload_when_run_then_custodian_and_event(
    world: _World,
) -> None:
    request = world.upload()
    assert request.ingest
    ingest = request.ingest.model_copy(update={"requester": REQUESTER})

    world.runner.execute(JOB, request.model_copy(update={"ingest": ingest}))

    trace_id = world.entries.retrieve_job_outcome(JOB).result
    assert trace_id
    (person,) = world.entries.retrieve_trace_people(trace_id)
    assert (person.subject, person.name, person.role, person.since) == (
        "custodian01",
        "lan",
        Role.TRACE_CUSTODIAN,
        CREATED_AT,
    )
    (event,) = world.events.events
    assert event.content == {
        "at": "2026-12-01T08:00:00.000000Z",
        "actor": "custodian01",
        "actor_role": "trace_custodian",
        "actor_method": "oidc",
        "action": "upload_trace",
        "object_kind": "trace",
        "object_id": trace_id,
        "result": "ok",
        "origin_address": "192.0.2.7",
        "session_id": "s-1",
        "details": {"files": 1},
    }


def test_given_declared_clock_when_run_then_times_are_corrected(
    world: _World,
) -> None:
    request = world.upload()
    assert request.ingest
    ingest = request.ingest.model_copy(
        update={"clock_offsets_ns": {"core": -9}}
    )

    world.runner.execute(JOB, request.model_copy(update={"ingest": ingest}))

    outcome = world.entries.retrieve_job_outcome(JOB)
    assert outcome.result
    assert world.entries.retrieve_trace(outcome.result).first_ts == 10


def test_given_job_with_result_when_run_again_then_only_uploads_go(
    world: _World, tmp_path: Path
) -> None:
    request = world.upload()
    world.runner.execute(JOB, request)
    # The worker stopped before it deleted the upload.
    again = world.upload()

    world.runner.execute(JOB, again)

    assert len(world.jobs.jobs) == 1
    assert not list((tmp_path / "incoming").iterdir())


def test_given_missing_upload_when_run_then_error_without_retry(
    world: _World,
) -> None:
    request = world.upload()
    assert request.ingest
    world.uploads.remove(request.ingest.files[0].upload_id)

    with pytest.raises(StageFailedError) as caught:
        world.runner.execute(JOB, request)

    assert caught.value.retry_limit == 0
    error = world.entries.retrieve_job_outcome(JOB).error
    assert error
    assert error.code == "resource.not_found"


@pytest.mark.parametrize(
    ("failure", "code", "limit"),
    [
        (TemporaryError("the disk is full"), "storage.unavailable", 3),
        (ToolError("tshark failed"), "tool.failed", 1),
        (ValueError("secret-value"), "internal.error", 0),
    ],
)
def test_given_failure_when_run_then_kind_sets_code_and_retries(
    world: _World,
    failure: Exception,
    code: str,
    limit: int,
    caplog: pytest.LogCaptureFixture,
) -> None:
    world.failure = failure

    with pytest.raises(StageFailedError) as caught:
        world.runner.execute(
            JOB, JobRequest(stage=Stage.PROBE, trace_id=TRACE_ID)
        )

    assert (str(caught.value), caught.value.retry_limit) == (code, limit)
    error = world.entries.retrieve_job_outcome(JOB).error
    assert error
    assert error.code == code
    assert "secret-value" not in error.detail
    assert "secret-value" not in "".join(r.getMessage() for r in caplog.records)


def test_given_failure_before_when_next_run_is_good_then_result_replaces_it(
    world: _World,
) -> None:
    request = world.upload()
    world.runner.abandon(JOB)
    assert world.entries.retrieve_job_outcome(JOB).error

    world.runner.execute(JOB, request)

    assert world.entries.retrieve_job_outcome(JOB).result


@pytest.mark.parametrize("stage", [Stage.INDEX, Stage.CORRELATE, Stage.DETECT])
def test_given_job_without_parameter_when_run_then_refused(
    world: _World, stage: Stage
) -> None:
    with pytest.raises(StageFailedError, match=r"input\.invalid"):
        world.runner.execute(JOB, JobRequest(stage=stage, trace_id=TRACE_ID))


def test_given_topology_when_run_then_stages_follow_up_to_s6(
    world: _World,
) -> None:
    world.add_trace()

    outcomes = world.run_chain(world.queue_decipher())

    assert [request.stage for request, _ in outcomes] == [
        Stage.PROBE,
        Stage.DECIPHER,
        Stage.INDEX,
        Stage.CORRELATE,
        Stage.DETECT,
    ]
    probe_key, manifest_id, indexed, correlation_rev, detection_rev = (
        outcome.result for _, outcome in outcomes
    )
    assert probe_key
    assert manifest_id
    assert detection_rev
    entries = world.entries
    assert entries.retrieve_probe_reference(TRACE_ID).probe_key == probe_key
    inputs = entries.retrieve_manifest(manifest_id).inputs
    assert inputs.topology_rev == build_topology().compute_rev()
    assert world.decode_as == ("x.port==8,a",)
    assert indexed == manifest_id
    directory = get_manifest_directory(TRACE_ID, manifest_id)
    assert world.artifacts.exists(directory / DECODE_REPORT_FILE)
    current = entries.retrieve_current_correlation(manifest_id)
    assert current.correlation_rev == correlation_rev
    (instance,) = entries.retrieve_instances(detection_rev)
    assert instance.variant_key == "4g/3a"
    assert entries.retrieve_trace(TRACE_ID).status is TraceStatus.DECODED


def test_given_same_request_when_run_again_then_same_results(
    world: _World,
) -> None:
    world.add_trace()
    first = world.run_chain(world.queue_decipher())
    world.entries.store_trace_status(TRACE_ID, TraceStatus.ARCHIVED)

    second = world.run_chain(world.queue_decipher())

    assert [outcome.result for _, outcome in first] == [
        outcome.result for _, outcome in second
    ]
    # A later state of the trace stays.
    assert world.entries.retrieve_trace(TRACE_ID).status is TraceStatus.ARCHIVED


def test_given_stage_that_fails_when_run_then_no_stage_follows(
    world: _World,
) -> None:
    world.add_trace()
    world.failure = ToolError("tshark failed")
    job_id = world.queue_decipher()

    with pytest.raises(StageFailedError):
        world.run_chain(job_id)

    assert list(world.jobs.jobs) == [job_id]


def test_given_instance_when_detail_job_runs_then_details_are_stored(
    world: _World,
) -> None:
    store_instance(world.entries)
    world.entries.store_bindings(
        [build_binding(INSTANCE, "4g/1a/main/s1", ("1540.0",))]
    )
    request = JobRequest(
        stage=Stage.DETAIL, trace_id=TRACE_ID, instance_id=INSTANCE_ID
    )

    world.runner.execute(JOB, request)

    assert world.entries.retrieve_job_outcome(JOB).result == INSTANCE_ID
    assert world.artifacts.exists(
        get_message_detail_path(TRACE_ID, MANIFEST_ID, "1540.0")
    )


def test_given_catalog_that_fails_when_run_then_error_reaches_the_queue(
    world: _World, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(_: JobOutcome) -> None:
        raise TemporaryError("the database does not answer")

    monkeypatch.setattr(world.entries, "store_job_outcome", fail)

    with pytest.raises(StageFailedError, match=r"storage\.unavailable"):
        world.runner.execute(JOB, world.upload())
