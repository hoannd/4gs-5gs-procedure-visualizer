"""Permission for a job: that of its trace, or of an upload before S1."""

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import HiddenTraceError
from psim_core.model.jobs import Job, Requester
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import read_trace_access
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


def get_job_object(job: Job) -> AuditObject:
    """Return a job as the audit log names it."""
    return AuditObject(kind=AuditObjectKind.JOB, object_id=str(job.job_id))


def check_job(
    job: Job,
    caller: Caller,
    action: Action,
    guard: AccessGuard,
    entries: ForStoringCatalogEntries,
) -> Requester:
    """Ask the policy for the action on the trace of the job.

    Raises:
        HiddenTraceError: The caller may not know that the job exists.
        AccessDeniedError: No role of the caller allows the action.
    """
    target = get_job_object(job)
    trace_id = job.request.trace_id
    if trace_id is None:
        return guard.check(caller, Action.UPLOAD_TRACE, target)
    try:
        return guard.check(
            caller, action, target, read_trace_access(entries, trace_id)
        )
    except HiddenTraceError:
        # The words of the queue. The usual words would give the trace ID.
        raise HiddenTraceError(f"the queue has no job {job.job_id}") from None
