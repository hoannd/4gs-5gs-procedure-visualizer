"""Run the stage that a job asks for, and queue the stage after it."""

import logging
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Final

from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.intake.usecases.ingest_trace_use_case import (
    IngestTraceUseCase,
    UploadedFile,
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
_CONTEXTS: Final = {Stage.INGEST: "intake", Stage.PROBE: "decoding"}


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
        open_ingest: Callable[[], AbstractContextManager[IngestTraceUseCase]],
        build_probe: Callable[[], ProbeTraceUseCase],
    ) -> None:
        """Take the ports, and how to get the use case of each stage."""
        self._uploads = uploads
        self._jobs = jobs
        self._entries = entries
        self._open_ingest = open_ingest
        self._build_probe = build_probe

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
            # The pipeline stops after S2: a person chooses the keys and the
            # Topology Map for S3 (SAD E.5.1).
            next_job_id = self._jobs.enqueue(
                JobRequest(stage=Stage.PROBE, trace_id=trace_id)
            )
            return JobOutcome(
                job_id=job_id, result=trace_id, next_job_id=next_job_id
            )
        if request.stage is Stage.PROBE and request.trace_id:
            result = self._build_probe().execute(request.trace_id)
            return JobOutcome(job_id=job_id, result=result.identifier)
        raise InputDataError(f"the worker cannot run {request.stage} yet")

    def _run_ingest(self, request: IngestRequest) -> str:
        files = [
            UploadedFile(file.capture_point, self._get_file(file.upload_id))
            for file in request.files
        ]
        with self._open_ingest() as use_case:
            return use_case.execute(files, request.trace_class).identifier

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
