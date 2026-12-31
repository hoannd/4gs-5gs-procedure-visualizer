"""Give the uploads of one capture session to a worker."""

from psim_core.intake.disk_reserve import check_disk_space
from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import ConflictError, InputDataError
from psim_core.model.jobs import IngestRequest, JobId, JobRequest
from psim_core.model.vocabulary import AuditObjectKind, Stage, TraceClass
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_queueing_jobs import ForQueueingJobs


class QueueIngestUseCase:
    """Check what a person can correct at once, then queue S1."""

    def __init__(
        self,
        uploads: ForStoringUploads,
        jobs: ForQueueingJobs,
        guard: AccessGuard,
    ) -> None:
        """Take the ports and the policy."""
        self._uploads = uploads
        self._jobs = jobs
        self._guard = guard

    def execute(self, request: IngestRequest, caller: Caller) -> JobId:
        """Return the job of S1. The job carries the caller as its requester.

        Raises:
            AccessDeniedError: The caller may not send a trace.
            NotFoundError: An upload does not exist.
            ConflictError: An upload is not complete.
            InputDataError: Two files have the same name, or the trace is a
                real one.
            StorageFullError: The disk has too little space for a new trace.
        """
        target = AuditObject(
            kind=AuditObjectKind.UPLOAD, object_id=request.files[0].upload_id
        )
        requester = self._guard.check(caller, Action.UPLOAD_TRACE, target)
        if request.trace_class is not TraceClass.LAB:
            # The protection of real traces is not complete before R1-24a.
            raise InputDataError(
                "this version does not accept real traces, use a lab trace"
            )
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
        check_disk_space(self._uploads.measure_space())
        return self._jobs.enqueue(
            JobRequest(
                stage=Stage.INGEST,
                ingest=request.model_copy(update={"requester": requester}),
            )
        )
