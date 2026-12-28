"""Give the uploads of one capture session to a worker."""

from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.model.errors import ConflictError, InputDataError
from psim_core.model.jobs import IngestRequest, JobId, JobRequest
from psim_core.model.vocabulary import Stage
from psim_core.ports.for_queueing_jobs import ForQueueingJobs


class QueueIngestUseCase:
    """Check what a person can correct at once, then queue S1."""

    def __init__(
        self, uploads: ForStoringUploads, jobs: ForQueueingJobs
    ) -> None:
        """Take the ports."""
        self._uploads = uploads
        self._jobs = jobs

    def execute(self, request: IngestRequest) -> JobId:
        """Return the job of S1.

        Raises:
            NotFoundError: An upload does not exist.
            ConflictError: An upload is not complete.
            InputDataError: Two files have the same name.
        """
        names = set()
        for file in request.files:
            upload = self._uploads.retrieve(file.upload_id)
            if not upload.complete:
                raise ConflictError(
                    f"{file.upload_id} has {upload.received} of "
                    f"{upload.size} bytes"
                )
            if upload.name in names:
                raise InputDataError("two uploaded files have the same name")
            names.add(upload.name)
        return self._jobs.enqueue(
            JobRequest(stage=Stage.INGEST, ingest=request)
        )
