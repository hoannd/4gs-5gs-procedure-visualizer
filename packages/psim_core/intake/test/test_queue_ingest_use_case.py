from pathlib import Path

import pytest

from psim_core.intake.usecases.queue_ingest_use_case import QueueIngestUseCase
from psim_core.model.errors import ConflictError, InputDataError, NotFoundError
from psim_core.model.jobs import IngestRequest, UploadReference
from psim_core.model.uploads import Upload, UploadRequest
from psim_core.model.vocabulary import Stage, TraceClass
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter


class _StubUploads:
    """Give uploads that the test sets."""

    def __init__(self, *uploads: Upload) -> None:
        self._uploads = {upload.upload_id: upload for upload in uploads}

    def create(self, request: UploadRequest) -> Upload:
        raise NotImplementedError

    def append(self, upload_id: str, offset: int, data: bytes) -> Upload:
        raise NotImplementedError

    def retrieve(self, upload_id: str) -> Upload:
        try:
            return self._uploads[upload_id]
        except KeyError:
            raise NotFoundError(upload_id) from None

    def retrieve_file(self, upload_id: str) -> Path:
        raise NotImplementedError

    def remove(self, upload_id: str) -> None:
        raise NotImplementedError

    def is_writable(self) -> bool:
        return True


def _build_upload(number: int, name: str, *, complete: bool = True) -> Upload:
    return Upload(
        upload_id=f"up-{number:032x}",
        name=name,
        size=4,
        received=4 if complete else 2,
        complete=complete,
    )


def _build_request(*numbers: int) -> IngestRequest:
    return IngestRequest(
        trace_class=TraceClass.LAB,
        files=tuple(
            UploadReference(upload_id=f"up-{number:032x}", capture_point="core")
            for number in numbers
        ),
    )


def test_given_complete_uploads_when_queued_then_s1_gets_them() -> None:
    uploads = _StubUploads(_build_upload(1, "a.pcap"), _build_upload(2, "b"))
    jobs = FakeJobsAdapter()
    request = _build_request(1, 2)

    job_id = QueueIngestUseCase(uploads, jobs).execute(request)

    queued = jobs.retrieve(job_id).request
    assert (queued.stage, queued.ingest) == (Stage.INGEST, request)


@pytest.mark.parametrize(
    ("numbers", "error"),
    [
        pytest.param((1, 9), NotFoundError, id="unknown"),
        pytest.param((1, 3), ConflictError, id="not_complete"),
        pytest.param((1, 2), InputDataError, id="same_name"),
        pytest.param((1, 1), InputDataError, id="twice"),
    ],
)
def test_given_wrong_uploads_when_queued_then_refused(
    numbers: tuple[int, ...], error: type[Exception]
) -> None:
    uploads = _StubUploads(
        _build_upload(1, "a.pcap"),
        _build_upload(2, "a.pcap"),
        _build_upload(3, "c.pcap", complete=False),
    )
    jobs = FakeJobsAdapter()

    with pytest.raises(error):
        QueueIngestUseCase(uploads, jobs).execute(_build_request(*numbers))

    assert not jobs.jobs
