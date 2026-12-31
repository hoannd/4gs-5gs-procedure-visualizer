from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

import pytest

from psim_core.intake.usecases.queue_ingest_use_case import QueueIngestUseCase
from psim_core.model.errors import (
    AccessDeniedError,
    ConflictError,
    InputDataError,
    NotFoundError,
    StorageFullError,
)
from psim_core.model.jobs import IngestRequest, UploadReference
from psim_core.model.uploads import DiskSpace, Upload, UploadRequest
from psim_core.model.vocabulary import Role, Stage, TraceClass
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.test.audit_samples import NOW, build_caller
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter
from psim_core.test.fake_reviewer_adapter import FakeReviewerAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter

CUSTODIAN = build_caller(Role.TRACE_CUSTODIAN)


class _StubUploads:
    """Give uploads that the test sets."""

    def __init__(self, *uploads: Upload) -> None:
        self._uploads = {upload.upload_id: upload for upload in uploads}
        self.space = DiskSpace(free=10, total=100)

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

    def retrieve_idle(self, since: datetime) -> Sequence[str]:
        raise NotImplementedError

    def measure_space(self) -> DiskSpace:
        return self.space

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


def _build_guard() -> AccessGuard:
    return AccessGuard(
        FakeAuditEventsAdapter(),
        FakeTimeAdapter(NOW),
        ReviewerRule(FakeReviewerAdapter()),
    )


def test_given_complete_uploads_when_queued_then_s1_gets_them() -> None:
    uploads = _StubUploads(_build_upload(1, "a.pcap"), _build_upload(2, "b"))
    jobs = FakeJobsAdapter()
    request = _build_request(1, 2)

    use_case = QueueIngestUseCase(uploads, jobs, _build_guard())
    job_id = use_case.execute(request, CUSTODIAN)

    queued = jobs.retrieve(job_id).request
    assert queued.stage is Stage.INGEST
    assert queued.ingest
    assert queued.ingest.files == request.files
    assert queued.ingest.requester
    assert queued.ingest.requester.subject == "custodian01"
    assert queued.ingest.requester.role is Role.TRACE_CUSTODIAN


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

    use_case = QueueIngestUseCase(uploads, jobs, _build_guard())
    with pytest.raises(error):
        use_case.execute(_build_request(*numbers), CUSTODIAN)

    assert not jobs.jobs


@pytest.mark.parametrize(
    ("role", "trace_class", "error"),
    [
        (Role.TRACE_CUSTODIAN, TraceClass.REAL, InputDataError),
        (Role.REVIEWER, TraceClass.LAB, AccessDeniedError),
    ],
)
def test_given_real_trace_or_wrong_role_when_queued_then_refused(
    role: Role, trace_class: TraceClass, error: type[Exception]
) -> None:
    uploads, jobs = _StubUploads(_build_upload(1, "a.pcap")), FakeJobsAdapter()
    request = _build_request(1).model_copy(update={"trace_class": trace_class})

    use_case = QueueIngestUseCase(uploads, jobs, _build_guard())
    with pytest.raises(error):
        use_case.execute(request, build_caller(role))

    assert not jobs.jobs


def test_given_disk_below_reserve_when_queued_then_refused() -> None:
    uploads, jobs = _StubUploads(_build_upload(1, "a.pcap")), FakeJobsAdapter()
    uploads.space = DiskSpace(free=99, total=1000)

    use_case = QueueIngestUseCase(uploads, jobs, _build_guard())
    with pytest.raises(StorageFullError, match="10 percent"):
        use_case.execute(_build_request(1), CUSTODIAN)

    assert not jobs.jobs
