"""The hourly task that deletes uploads, on a real directory."""

import hashlib
import logging
import os
from collections.abc import Sequence
from datetime import timedelta
from pathlib import Path

import pytest

from psim_adapters.filesystem.filesystem_uploads_adapter import (
    FilesystemUploadsAdapter,
)
from psim_core.intake.usecases.remove_idle_uploads_use_case import (
    RemoveIdleUploadsUseCase,
)
from psim_core.model.errors import NotFoundError, TemporaryError
from psim_core.model.jobs import (
    IngestRequest,
    Job,
    JobId,
    JobRequest,
    UploadReference,
)
from psim_core.model.uploads import UploadRequest
from psim_core.model.vocabulary import JobState, Stage, TraceClass
from psim_core.test.audit_samples import NOW
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_worker.upload_cleaner import remove_idle_uploads

DATA = b"the packets"
REQUEST = UploadRequest(
    name="secret-name.pcap",
    size=len(DATA),
    sha256=hashlib.sha256(DATA).hexdigest(),
)


def _add_upload(root: Path, hours: float, *, complete: bool = False) -> str:
    """Make an upload that got its last data some hours before NOW."""
    uploads = FilesystemUploadsAdapter(root)
    upload_id = uploads.create(REQUEST).upload_id
    uploads.append(upload_id, 0, DATA if complete else DATA[:4])
    moment = (NOW - timedelta(hours=hours)).timestamp()
    directory = root / upload_id
    for path in (*directory.rglob("*"), directory):
        os.utime(path, (moment, moment))
    return upload_id


def _queue_ingest(jobs: FakeJobsAdapter, upload_id: str) -> JobId:
    file = UploadReference(upload_id=upload_id, capture_point="core")
    return jobs.enqueue(
        JobRequest(
            stage=Stage.INGEST,
            ingest=IngestRequest(trace_class=TraceClass.LAB, files=(file,)),
        )
    )


def test_given_uploads_when_a_day_old_then_only_unused_ones_go(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    jobs = FakeJobsAdapter()
    broken = _add_upload(tmp_path, 25)
    recent = _add_upload(tmp_path, 23)
    waiting = _add_upload(tmp_path, 25, complete=True)
    _queue_ingest(jobs, waiting)
    failed = _add_upload(tmp_path, 25, complete=True)
    jobs.set_state(_queue_ingest(jobs, failed), JobState.FAILED)
    (tmp_path / "other").mkdir()
    uploads = FilesystemUploadsAdapter(tmp_path)
    use_case = RemoveIdleUploadsUseCase(uploads, jobs, FakeTimeAdapter(NOW))

    remove_idle_uploads(use_case)

    for upload_id in (broken, failed):
        with pytest.raises(NotFoundError):
            uploads.retrieve(upload_id)
    left = {path.name for path in tmp_path.iterdir()}
    assert left == {recent, waiting, "other"}
    (record,) = caplog.records
    assert record.getMessage().endswith("24 hours: 2")
    assert REQUEST.name not in caplog.text

    remove_idle_uploads(use_case)
    assert len(caplog.records) == 1


def test_given_queue_without_answer_when_cleaned_then_nothing_goes(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    class _BrokenJobs(FakeJobsAdapter):
        def retrieve_open_ingests(self) -> Sequence[Job]:
            raise TemporaryError("no database")

    upload_id = _add_upload(tmp_path, 25)
    uploads = FilesystemUploadsAdapter(tmp_path)

    remove_idle_uploads(
        RemoveIdleUploadsUseCase(uploads, _BrokenJobs(), FakeTimeAdapter(NOW))
    )

    assert uploads.retrieve(upload_id).received == 4
    assert caplog.records[0].levelno == logging.WARNING
