"""Test the job handler with the real use cases of S1 and S2."""

import hashlib
from contextlib import nullcontext
from pathlib import Path

import pytest

from psim_adapters.filesystem.filesystem_uploads_adapter import (
    FilesystemUploadsAdapter,
)
from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.intake.usecases.ingest_trace_use_case import IngestTraceUseCase
from psim_core.model.errors import TemporaryError, ToolError
from psim_core.model.identifiers import CapturedFrame
from psim_core.model.jobs import (
    IngestRequest,
    JobId,
    JobOutcome,
    JobRequest,
    UploadReference,
)
from psim_core.model.uploads import UploadRequest
from psim_core.model.vocabulary import Stage, TraceClass
from psim_core.test.catalog_samples import TRACE_ID
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_captures_adapter import FakeCapturesAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter
from psim_core.test.fake_probe_frames_adapter import FakeProbeFramesAdapter
from psim_core.test.fake_traces_adapter import FakeTracesAdapter
from psim_core.test.pipeline_samples import INPUTS
from psim_core.test.probe_samples import RULES
from psim_worker.stage_runner import StageFailedError, StageRunner

NAME = "a.pcap"
DATA = b"a file"
JOB = JobId(41)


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
        self.entries = FakeCatalogEntriesAdapter()
        self.failure: Exception | None = None
        file = directory / "merged.pcapng"
        file.write_bytes(b"merged")
        traces = _KeepingTraces(file)
        artifacts = FakeArtifactsAdapter(directory)
        self._ingest = IngestTraceUseCase(
            FakeCapturesAdapter(
                directory, {NAME: [CapturedFrame(1, 0, 1, 1, b"a")]}
            ),
            traces,
            self.entries,
            artifacts,
            RULES.user_plane,
        )
        self._probe = ProbeTraceUseCase(
            FakeProbeFramesAdapter([]),
            traces,
            artifacts,
            RULES,
            INPUTS.tools.wireshark,
        )
        self.runner = StageRunner(
            self.uploads,
            self.jobs,
            self.entries,
            lambda: nullcontext(self._ingest),
            self._build_probe,
        )

    def _build_probe(self) -> ProbeTraceUseCase:
        if self.failure:
            raise self.failure
        return self._probe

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


def test_given_job_with_result_when_run_again_then_nothing_happens(
    world: _World,
) -> None:
    request = world.upload()
    world.runner.execute(JOB, request)

    world.runner.execute(JOB, request)

    assert len(world.jobs.jobs) == 1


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


def test_given_later_stage_when_run_then_refused(world: _World) -> None:
    with pytest.raises(StageFailedError, match=r"input\.invalid"):
        world.runner.execute(
            JOB, JobRequest(stage=Stage.INDEX, trace_id=TRACE_ID)
        )


def test_given_catalog_that_fails_when_run_then_error_reaches_the_queue(
    world: _World, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(_: JobOutcome) -> None:
        raise TemporaryError("the database does not answer")

    monkeypatch.setattr(world.entries, "store_job_outcome", fail)

    with pytest.raises(StageFailedError, match=r"storage\.unavailable"):
        world.runner.execute(JOB, world.upload())
