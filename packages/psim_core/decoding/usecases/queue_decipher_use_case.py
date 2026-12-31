"""Queue the stages that make a Decode Manifest and its results."""

from collections.abc import Sequence

from psim_core.model import TopologyMap
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.decode_manifest import build_key_log_scope
from psim_core.model.errors import NotFoundError
from psim_core.model.jobs import DecipherRequest, JobId, JobRequest
from psim_core.model.vocabulary import AuditObjectKind, Stage
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import (
    check_not_purged,
    read_trace_access,
)
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class QueueDecipherUseCase:
    """Start S2 with the keys of a person. S3 to S6 follow by themselves.

    S3 needs a Probe report for the same keys and the same version of PSIM.
    S2 gives an old report at once when it fits, so it always runs first.
    """

    def __init__(
        self,
        jobs: ForQueueingJobs,
        entries: ForStoringCatalogEntries,
        guard: AccessGuard,
    ) -> None:
        """Take the queue, the catalog and the policy."""
        self._jobs = jobs
        self._entries = entries
        self._guard = guard

    def execute(
        self,
        topology: TopologyMap,
        key_ids: Sequence[str],
        decode_as: Sequence[str],
        caller: Caller,
    ) -> JobId:
        """Return the job of S2 for the trace of the Topology Map.

        Raises:
            NotFoundError: The trace does not exist, or the caller may not
                know that it exists. Or it has no key with one of the IDs.
            AccessDeniedError: The caller may not run the pipeline, or may
                not use the keys of the trace.
            InputDataError: Two nodes have the same address.
            ConflictError: Somebody deleted the trace.
        """
        trace_id = topology.trace
        target = AuditObject(kind=AuditObjectKind.TRACE, object_id=trace_id)
        access = read_trace_access(self._entries, trace_id)
        requester = self._guard.check(
            caller, Action.RUN_PIPELINE, target, access
        )
        check_not_purged(self._entries.retrieve_trace(trace_id))
        topology.check_addresses()
        details: dict[str, str | int | bool] = {
            "stage": Stage.DECIPHER.value,
            "topology_rev": topology.compute_rev(),
        }
        if key_ids:
            self._guard.check(caller, Action.MANAGE_KEYS, target, access)
            for key_id in key_ids:
                self._check_key(key_id, trace_id)
            details["key_ids"] = " ".join(sorted(set(key_ids)))
        request = JobRequest(
            stage=Stage.PROBE,
            trace_id=trace_id,
            decipher=DecipherRequest(
                topology=topology,
                key_ids=tuple(sorted(set(key_ids))),
                # The order of the rules has no effect either.
                decode_as=tuple(sorted(set(decode_as))),
                requester=requester,
            ),
        )
        self._guard.record(
            requester, Action.RUN_PIPELINE, target, details=details
        )
        return self._jobs.enqueue(request)

    def _check_key(self, key_id: str, trace_id: str) -> None:
        # The words do not tell that another trace has a key with this ID.
        missing = NotFoundError(f"the trace has no key {key_id}")
        try:
            key = self._entries.retrieve_key_reference(key_id)
        except NotFoundError:
            raise missing from None
        if key.scope != build_key_log_scope(trace_id):
            raise missing
