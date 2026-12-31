"""Run the stage that a job asks for, and queue the stage after it."""

import logging
from collections.abc import Callable, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from psim_core.binding.usecases.bind_instance_use_case import (
    BindInstanceUseCase,
)
from psim_core.correlation.usecases.correlate_messages_use_case import (
    CorrelateMessagesUseCase,
)
from psim_core.decoding.usecases.build_decode_inputs_use_case import (
    BuildDecodeInputsUseCase,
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
from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.intake.usecases.ingest_trace_use_case import (
    IngestTraceUseCase,
    UploadedFile,
)
from psim_core.intake.usecases.record_uploader_use_case import (
    RecordUploaderUseCase,
)
from psim_core.model.audit import Caller
from psim_core.model.errors import InputDataError, NotFoundError, PsimError
from psim_core.model.identifiers import shorten_trace_id
from psim_core.model.jobs import (
    CONTENT_PARAMETER,
    CORRELATION_PARAMETER,
    MANIFEST_PARAMETER,
    ApproveDecision,
    DecipherRequest,
    DecisionRequest,
    DefaultDecision,
    IngestRequest,
    JobError,
    JobId,
    JobOutcome,
    JobRequest,
    PublishDecision,
    ReturnDecision,
    WithdrawDecision,
)
from psim_core.model.review import BindingSetId
from psim_core.model.trace_reports import ProbeReference
from psim_core.model.vocabulary import PrivacyProfile, Stage, TraceStatus
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.usecases.approve_pack_use_case import (
    ApprovalRequest,
    ApprovePackUseCase,
)
from psim_core.publication.usecases.publish_pack_use_case import (
    PublicationRequest,
    PublishPackUseCase,
)
from psim_core.publication.usecases.return_review_use_case import (
    ReturnReviewUseCase,
)
from psim_core.publication.usecases.set_default_pack_use_case import (
    SetDefaultPackUseCase,
)
from psim_core.publication.usecases.withdraw_pack_use_case import (
    WithdrawPackUseCase,
)

_LOG: Final = logging.getLogger(__name__)
_CONTEXTS: Final = {
    Stage.INGEST: "intake",
    Stage.PROBE: "decoding",
    Stage.DECIPHER: "decoding",
    Stage.INDEX: "decoding",
    Stage.CORRELATE: "correlation",
    Stage.DETECT: "detection",
    Stage.BIND: "binding",
    Stage.DETAIL: "decoding",
    Stage.PUBLISH: "publication",
}


@dataclass(frozen=True, slots=True)
class StageFactories:
    """How to get the use case of each stage that the worker runs."""

    open_ingest: Callable[[], AbstractContextManager[IngestTraceUseCase]]
    build_probe: Callable[[], ProbeTraceUseCase]
    # The argument has the ports of the trace, as for `tshark -d`.
    open_decode_inputs: Callable[
        [Sequence[str]], AbstractContextManager[BuildDecodeInputsUseCase]
    ]
    open_decipher: Callable[[], AbstractContextManager[DecipherTraceUseCase]]
    open_index: Callable[[], AbstractContextManager[RunIndexPassUseCase]]
    open_correlate: Callable[
        [], AbstractContextManager[CorrelateMessagesUseCase]
    ]
    open_detect: Callable[[], AbstractContextManager[DetectProceduresUseCase]]
    open_bind: Callable[[], AbstractContextManager[BindInstanceUseCase]]
    open_detail: Callable[[], AbstractContextManager[RunDetailPassUseCase]]
    # The parts of S9.
    open_return: Callable[[], AbstractContextManager[ReturnReviewUseCase]]
    open_approve: Callable[[], AbstractContextManager[ApprovePackUseCase]]
    open_publish: Callable[[], AbstractContextManager[PublishPackUseCase]]
    open_withdraw: Callable[[], AbstractContextManager[WithdrawPackUseCase]]
    open_set_default: Callable[
        [], AbstractContextManager[SetDefaultPackUseCase]
    ]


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
            self._remove_uploads(request)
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
        self._remove_uploads(request)
        _LOG.info("the stage is complete", extra=fields)

    def abandon(self, job_id: JobId) -> None:
        """Keep the reason why a job does not run again."""
        self._store_error(
            job_id, "worker.stopped", "each worker that ran this job stopped"
        )

    def _remove_uploads(self, request: JobRequest) -> None:
        # The vault has the files now. A copy here would outlive the trace.
        for file in request.ingest.files if request.ingest else ():
            self._uploads.remove(file.upload_id)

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
            return self._continue(
                job_id,
                trace_id,
                JobRequest(stage=Stage.PROBE, trace_id=trace_id),
            )
        if request.instance_id:
            return self._run_for_instance(job_id, request.instance_id, request)
        if request.trace_id:
            outcome = self._run_analysis(job_id, request.trace_id, request)
            if outcome:
                return outcome
        raise InputDataError(f"the worker cannot run {request.stage} yet")

    def _run_analysis(
        self, job_id: JobId, trace_id: str, request: JobRequest
    ) -> JobOutcome | None:
        """Run one of S2 to S6. Return None for another stage.

        The pipeline stops after S2 until a person gives the Topology Map
        (SAD E.5.1), and after S6 until a person chooses an instance.
        """
        following: JobRequest | None = None

        def follow(stage: Stage, parameter: str) -> JobRequest:
            return JobRequest(
                stage=stage, trace_id=trace_id, parameters={parameter: result}
            )

        match request.stage:
            case Stage.PROBE:
                result = self._run_probe(trace_id, request.decipher)
                if request.decipher:
                    following = request.model_copy(
                        update={"stage": Stage.DECIPHER}
                    )
            case Stage.DECIPHER if request.decipher:
                result = self._run_decipher(request.decipher)
                following = follow(Stage.INDEX, MANIFEST_PARAMETER)
            case Stage.INDEX:
                result = _get_parameter(request, MANIFEST_PARAMETER)
                with self._factories.open_index() as index:
                    index.execute(result)
                following = follow(Stage.CORRELATE, MANIFEST_PARAMETER)
            case Stage.CORRELATE:
                manifest_id = _get_parameter(request, MANIFEST_PARAMETER)
                with self._factories.open_correlate() as correlate:
                    result = correlate.execute(manifest_id).identifier
                following = follow(Stage.DETECT, CORRELATION_PARAMETER)
            case Stage.DETECT:
                result = self._run_detect(trace_id, request)
            case _:
                return None
        if following is None:
            return JobOutcome(job_id=job_id, result=result)
        return self._continue(job_id, result, following)

    def _run_for_instance(
        self, job_id: JobId, instance_id: str, request: JobRequest
    ) -> JobOutcome:
        """Run one of S7 to S9.

        The pipeline stops after S8 until a person sends the bindings to the
        reviewer.
        """
        if request.decision:
            return JobOutcome(
                job_id=job_id,
                result=self._run_decision(instance_id, request.decision),
            )
        if request.stage is Stage.DETAIL:
            with self._factories.open_detail() as detail:
                detail.execute(instance_id)
            return JobOutcome(job_id=job_id, result=instance_id)
        content_rev = _get_parameter(request, CONTENT_PARAMETER)
        with self._factories.open_bind() as bind:
            bind.execute(instance_id, content_rev)
        return self._continue(
            job_id,
            str(BindingSetId(instance_id, content_rev)),
            request.model_copy(
                update={"stage": Stage.DETAIL, "parameters": {}}
            ),
        )

    def _run_decision(self, instance_id: str, request: DecisionRequest) -> str:
        """Do what a reviewer decided, as this person.

        The use case asks the policy again: a person can lose a role while
        the job waits.

        Returns:
            The binding set that goes back, or the pack.
        """
        decision = request.decision
        caller = Caller.from_requester(
            request.requester,
            # The endpoint asked for this permission before the job.
            raw_permission=isinstance(decision, ApproveDecision)
            and decision.privacy_profile is PrivacyProfile.RAW,
        )
        match decision:
            case ReturnDecision():
                with self._factories.open_return() as use_case:
                    use_case.execute(
                        instance_id,
                        decision.content_rev,
                        decision.comment,
                        caller,
                    )
                return str(BindingSetId(instance_id, decision.content_rev))
            case ApproveDecision():
                with self._factories.open_approve() as approve:
                    return approve.execute(
                        ApprovalRequest.from_decision(instance_id, decision),
                        caller,
                    ).identifier
            case PublishDecision():
                with self._factories.open_publish() as publish:
                    return publish.execute(
                        PublicationRequest.from_decision(decision), caller
                    ).identifier
            case WithdrawDecision():
                with self._factories.open_withdraw() as withdraw:
                    return withdraw.execute(
                        decision.pack_id, decision.reason, caller
                    ).pack_id
            case DefaultDecision():
                with self._factories.open_set_default() as set_default:
                    return set_default.execute(
                        decision.pack_id, caller
                    ).identifier

    def _continue(
        self, job_id: JobId, result: str, request: JobRequest
    ) -> JobOutcome:
        """Queue the next stage, and return the outcome of this one."""
        # The key of the client belongs to the first job only.
        next_job_id = self._jobs.enqueue(
            request.model_copy(update={"client_key": None})
        )
        return JobOutcome(job_id=job_id, result=result, next_job_id=next_job_id)

    def _run_probe(
        self, trace_id: str, decipher: DecipherRequest | None
    ) -> str:
        use_case = self._factories.build_probe()
        probe_key = use_case.execute(
            trace_id, decipher.key_ids if decipher else ()
        ).identifier
        draft = use_case.retrieve_draft(trace_id, probe_key)
        self._entries.store_probe_reference(
            trace_id,
            ProbeReference(
                probe_key=probe_key, draft_key=draft.inputs.compute_key()
            ),
        )
        return probe_key

    def _run_decipher(self, request: DecipherRequest) -> str:
        with self._factories.open_decode_inputs(request.decode_as) as build:
            inputs = build.execute(request.topology, request.key_ids)
        with self._factories.open_decipher() as use_case:
            return use_case.execute(
                inputs, request.topology, request.requester.subject
            ).identifier

    def _run_detect(self, trace_id: str, request: JobRequest) -> str:
        with self._factories.open_detect() as use_case:
            revision = use_case.execute(
                _get_parameter(request, CORRELATION_PARAMETER)
            ).identifier
        if self._entries.retrieve_trace(trace_id).status is (
            TraceStatus.INGESTED
        ):
            self._entries.store_trace_status(trace_id, TraceStatus.DECODED)
        return revision

    def _run_ingest(self, request: IngestRequest) -> str:
        files = [
            UploadedFile(file.capture_point, self._get_file(file.upload_id))
            for file in request.files
        ]
        with self._factories.open_ingest() as use_case:
            return use_case.execute(
                files, request.trace_class, request.clock_offsets_ns
            ).identifier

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


def _get_parameter(request: JobRequest, name: str) -> str:
    value = request.parameters.get(name)
    if value is None:
        raise InputDataError(
            f"the job of {request.stage} needs the parameter {name}"
        )
    return value
