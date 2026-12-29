"""Run the stage that a job asks for, and queue the stage after it."""

import logging
from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.decoding.usecases.run_detail_pass_use_case import (
    RunDetailPassUseCase,
)
from psim_core.decoding.usecases.run_index_pass_use_case import (
    RunIndexPassUseCase,
)
from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.intake.usecases.ingest_trace_use_case import (
    IngestTraceUseCase,
    UploadedFile,
)
from psim_core.intake.usecases.record_uploader_use_case import (
    RecordUploaderUseCase,
)
from psim_core.model.errors import InputDataError, NotFoundError, PsimError
from psim_core.model.identifiers import shorten_trace_id
from psim_core.model.jobs import (
    IngestRequest,
    JobError,
    JobId,
    JobOutcome,
    JobRequest,
)
from psim_core.model.vocabulary import Stage
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)

_LOG: Final = logging.getLogger(__name__)
_CONTEXTS: Final = {
    Stage.INGEST: "intake",
    Stage.PROBE: "decoding",
    Stage.INDEX: "decoding",
    Stage.DETAIL: "decoding",
}
# Parameter of the job of S4: which manifest of the trace to index.
MANIFEST_PARAMETER: Final = "manifest_id"


@dataclass(frozen=True, slots=True)
class StageFactories:
    """How to get the use case of each stage that the worker runs."""

    open_ingest: Callable[[], AbstractContextManager[IngestTraceUseCase]]
    build_probe: Callable[[], ProbeTraceUseCase]
    open_index: Callable[[], AbstractContextManager[RunIndexPassUseCase]]
    open_detail: Callable[[], AbstractContextManager[RunDetailPassUseCase]]


class StageFailedError(Exception):
    """A stage failed. The queue may see this error: it has no data."""

    def __init__(self, code: str, retry_limit: int) -> None:
        """Take the code of the failure and the limit of its kind."""
        super().__init__(code)
        self.retry_limit = retry_limit


class StageRunner:
    """Handler of the jobs. It has no rule that the program `psim` lacks."""

    def __init__(
        self,
        uploads: ForStoringUploads,
        jobs: ForQueueingJobs,
        entries: ForStoringCatalogEntries,
        uploaders: RecordUploaderUseCase,
        factories: StageFactories,
    ) -> None:
        """Take the ports, and how to get the use case of each stage."""
        self._uploaders = uploaders
        self._uploads = uploads
        self._jobs = jobs
        self._entries = entries
        self._factories = factories

    def execute(self, job_id: JobId, request: JobRequest) -> None:
        """Run one job and keep its outcome.

        Raises:
            StageFailedError: The stage failed. The outcome has the reason.
        """
        fields: dict[str, object] = {
            "job_id": job_id,
            "stage": request.stage.value,
            "context": _CONTEXTS.get(request.stage),
        }
        if request.trace_id:
            fields["trace_id"] = shorten_trace_id(request.trace_id)
        if self._is_done(job_id):
            # The worker stopped after the outcome and before the end.
            _LOG.info("the job has a result already", extra=fields)
            return
        _LOG.info("the stage starts", extra=fields)
        try:
            outcome = self._run(job_id, request)
            self._entries.store_job_outcome(outcome)
        except PsimError as err:
            _LOG.warning("the stage failed: %s", err.code, extra=fields)
            self._store_error(job_id, err.code, str(err))
            raise StageFailedError(err.code, err.retry_limit) from None
        except Exception as err:
            _LOG.exception("the stage has a fault", extra=fields)
            self._store_error(
                job_id,
                PsimError.code,
                f"a fault in PSIM, look for job {job_id} in the log",
            )
            raise StageFailedError(PsimError.code, 0) from err
        if request.ingest:
            for file in request.ingest.files:
                self._uploads.remove(file.upload_id)
        _LOG.info("the stage is complete", extra=fields)

    def abandon(self, job_id: JobId) -> None:
        """Keep the reason why a job does not run again."""
        self._store_error(
            job_id, "worker.stopped", "each worker that ran this job stopped"
        )

    def _is_done(self, job_id: JobId) -> bool:
        try:
            return self._entries.retrieve_job_outcome(job_id).error is None
        except NotFoundError:
            return False

    def _run(self, job_id: JobId, request: JobRequest) -> JobOutcome:
        if request.ingest:
            trace_id = self._run_ingest(request.ingest)
            if request.ingest.requester:
                self._uploaders.execute(
                    trace_id,
                    request.ingest.requester,
                    len(request.ingest.files),
                )
            # The pipeline stops after S2: a person chooses the keys and the
            # Topology Map for S3 (SAD E.5.1).
            next_job_id = self._jobs.enqueue(
                JobRequest(stage=Stage.PROBE, trace_id=trace_id)
            )
            return JobOutcome(
                job_id=job_id, result=trace_id, next_job_id=next_job_id
            )
        if request.stage is Stage.PROBE and request.trace_id:
            result = self._factories.build_probe().execute(request.trace_id)
            return JobOutcome(job_id=job_id, result=result.identifier)
        if request.stage is Stage.INDEX:
            return JobOutcome(job_id=job_id, result=self._run_index(request))
        if request.stage is Stage.DETAIL and request.instance_id:
            with self._factories.open_detail() as use_case:
                use_case.execute(request.instance_id)
            return JobOutcome(job_id=job_id, result=request.instance_id)
        raise InputDataError(f"the worker cannot run {request.stage} yet")

    def _run_ingest(self, request: IngestRequest) -> str:
        files = [
            UploadedFile(file.capture_point, self._get_file(file.upload_id))
            for file in request.files
        ]
        with self._factories.open_ingest() as use_case:
            return use_case.execute(
                files, request.trace_class, request.clock_offsets_ns
            ).identifier

    def _run_index(self, request: JobRequest) -> str:
        manifest_id = request.parameters.get(MANIFEST_PARAMETER)
        if manifest_id is None:
            raise InputDataError(
                f"the job of S4 needs the parameter {MANIFEST_PARAMETER}"
            )
        with self._factories.open_index() as use_case:
            return use_case.execute(manifest_id).identifier

    def _get_file(self, upload_id: str) -> Path:
        return self._uploads.retrieve_file(upload_id)

    def _store_error(self, job_id: JobId, code: str, detail: str) -> None:
        try:
            self._entries.store_job_outcome(
                JobOutcome(
                    job_id=job_id, error=JobError(code=code, detail=detail)
                )
            )
        except PsimError as err:
            # The database can be the reason of the failure.
            _LOG.warning(
                "the error is not stored: %s",
                err.code,
                extra={"job_id": job_id},
            )
