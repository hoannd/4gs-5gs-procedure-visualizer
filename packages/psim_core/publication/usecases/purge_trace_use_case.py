"""Delete a trace and everything that could name its subscribers.

SAD C.1.5 gives the rule, and ADR-PSIM-064 the order. The published packs
with false values stay, because nothing in them is real.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Final

from psim_core.model import Trace
from psim_core.model.access import Action
from psim_core.model.artifact_paths import (
    get_ingest_report_path,
    get_pack_directory,
    get_published_pack_directory,
)
from psim_core.model.audit import AuditObject, Caller, check_reason
from psim_core.model.catalog import CatalogedPack
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.identifiers import parse_run_counter, shorten_trace_id
from psim_core.model.jobs import Job, Requester
from psim_core.model.vocabulary import (
    AuditObjectKind,
    JobState,
    PackStatus,
    PrivacyProfile,
    TraceStatus,
)
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import read_trace_access
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_keys import ForStoringKeys
from psim_core.ports.for_storing_traces import ForStoringTraces
from psim_core.publication.evidence_index import find_variant
from psim_core.publication.pack_withdrawer import PackWithdrawer
from psim_core.publication.ports.for_storing_pseudonym_secrets import (
    ForStoringPseudonymSecrets,
)
from psim_core.publication.publication_pointers import (
    PUBLISH_ROOT,
    PublicationPointers,
)

_WERE_PUBLISHED: Final = frozenset(
    {PackStatus.PUBLISHED, PackStatus.SUPERSEDED}
)


@dataclass(frozen=True, slots=True)
class TracePurge:
    """What a deletion takes away, and what it leaves."""

    trace: Trace
    key_ids: tuple[str, ...]
    removed_packs: tuple[str, ...]
    kept_packs: tuple[str, ...]
    # Nothing is left to delete.
    is_done: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class PurgePorts:
    """The stores that have data of a trace."""

    traces: ForStoringTraces
    keys: ForStoringKeys
    secrets: ForStoringPseudonymSecrets
    artifacts: ForStoringArtifacts
    entries: ForStoringCatalogEntries
    jobs: ForQueueingJobs


@dataclass(slots=True)
class _Packs:
    kept: list[CatalogedPack] = field(default_factory=list)
    removed: list[CatalogedPack] = field(default_factory=list)


class PurgeTraceUseCase:
    """Delete the files first, and the rows of the catalog last.

    The rows tell which files there are. So a deletion that stopped in the
    middle continues with the same command, and the status `purged` means
    that everything is gone.
    """

    def __init__(self, ports: PurgePorts, guard: AccessGuard) -> None:
        """Take all stores, the policy and the audit log."""
        self._ports = ports
        self._guard = guard
        self._pointers = PublicationPointers(ports.artifacts)
        self._withdrawer = PackWithdrawer(ports.entries, ports.artifacts)

    def plan(self, trace_id: str, caller: Caller) -> TracePurge:
        """Tell what `execute` would do, and change nothing.

        Raises:
            NotFoundError: The trace does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
        """
        self._check(trace_id, caller)
        return self._describe(trace_id)

    def execute(self, trace_id: str, reason: str, caller: Caller) -> TracePurge:
        """Delete the trace. Nobody can undo this.

        Returns:
            What was there. `is_done` is true when there was nothing to
            delete, and then the audit log gets no event.

        Raises:
            NotFoundError: The trace does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
            InputDataError: The audit log cannot take the reason.
            ConflictError: A job of the trace runs.
            TemporaryError: A store does not answer. Run the command again.
        """
        requester = self._check(trace_id, caller)
        reason = check_reason(reason)
        found = self._describe(trace_id)
        if found.is_done:
            return found
        jobs = self._ports.jobs.retrieve_trace_jobs(trace_id)
        # A stage that runs would write new files after the deletion.
        _check_no_job_runs(jobs)
        self._record(requester, found, reason)
        for job in jobs:
            if job.state is JobState.QUEUED:
                self._ports.jobs.cancel(job.job_id)
        # A worker can take a job a moment before the end of its wait.
        jobs = self._ports.jobs.retrieve_trace_jobs(trace_id)
        _check_no_job_runs(jobs)
        self._withdraw_raw_packs(trace_id)
        # The secrets go first: without them, no rest of a file has a use.
        for key_id in found.key_ids:
            self._ports.keys.remove(key_id)
        self._ports.secrets.remove(trace_id)
        self._ports.traces.remove(trace_id)
        self._ports.artifacts.remove(_get_evidence_directory(trace_id))
        for job in jobs:
            # The queue tells which outcomes belong to the trace.
            self._ports.entries.remove_job_outcome(job.job_id)
            self._ports.jobs.remove(job.job_id)
        with self._ports.artifacts.lock(PUBLISH_ROOT):
            packs = self._sort_packs(trace_id)
            self._remove_pack_files(trace_id, packs)
            self._ports.entries.purge_trace(
                trace_id, _link_packs(packs.kept, packs.removed)
            )
        return found

    def _check(self, trace_id: str, caller: Caller) -> Requester:
        return self._guard.check(
            caller,
            Action.PURGE_TRACE,
            _get_object(trace_id),
            read_trace_access(self._ports.entries, trace_id),
        )

    def _describe(self, trace_id: str) -> TracePurge:
        trace = self._ports.entries.retrieve_trace(trace_id)
        packs = self._sort_packs(trace_id)
        return TracePurge(
            trace=trace,
            key_ids=tuple(
                key.key_id
                for key in self._ports.entries.retrieve_trace_keys(trace_id)
            ),
            removed_packs=tuple(pack.pack_id for pack in packs.removed),
            kept_packs=tuple(pack.pack_id for pack in packs.kept),
            is_done=trace.status is TraceStatus.PURGED
            and not packs.removed
            and not self._has_files(trace_id),
        )

    def _has_files(self, trace_id: str) -> bool:
        """Find what a program wrote after the deletion."""
        try:
            self._ports.secrets.retrieve(trace_id)
        except NotFoundError:
            return self._ports.traces.exists(
                trace_id
            ) or self._ports.artifacts.exists(_get_evidence_directory(trace_id))
        except InputDataError:
            # A damaged secret is still a file.
            pass
        return True

    def _record(
        self, requester: Requester, found: TracePurge, reason: str
    ) -> None:
        # Before the first deletion: a deletion without an event is worse
        # than an event of a deletion that stopped.
        self._guard.record(
            requester,
            Action.PURGE_TRACE,
            _get_object(found.trace.trace_id),
            reason=reason,
            details={
                "trace_class": found.trace.trace_class.value,
                "keys": len(found.key_ids),
                "removed_packs": len(found.removed_packs),
                "kept_packs": len(found.kept_packs),
            },
        )

    def _sort_packs(self, trace_id: str) -> _Packs:
        index = self._pointers.read_index()
        packs = _Packs()
        for pack in self._ports.entries.retrieve_packs(trace_id):
            # A publication that stopped has the pointer before the status.
            is_public = pack.status in _WERE_PUBLISHED or (
                index is not None
                and find_variant(index, pack.pack_id) is not None
            )
            is_false = pack.privacy_profile is PrivacyProfile.PSEUDONYMIZED
            (packs.kept if is_public and is_false else packs.removed).append(
                pack
            )
        return packs

    def _withdraw_raw_packs(self, trace_id: str) -> None:
        """Take real values away from the viewers, the newest pack first.

        An older pack with false values that a raw one had replaced is the
        published one again.
        """
        for pack in reversed(self._sort_packs(trace_id).removed):
            index = self._pointers.read_index()
            if pack.status in _WERE_PUBLISHED or (
                index is not None
                and find_variant(index, pack.pack_id) is not None
            ):
                # The event of the deletion counts these packs.
                self._withdrawer.withdraw(pack.pack_id, lambda _: None)

    def _remove_pack_files(self, trace_id: str, packs: _Packs) -> None:
        for pack in packs.removed:
            for directory in (
                get_published_pack_directory(pack.pack_id),
                get_pack_directory(pack.pack_id),
            ):
                self._ports.artifacts.remove(directory)
        # An approval that stopped leaves a directory without a row, and its
        # number is always the next one.
        numbers = [
            parse_run_counter(pack.pack_id)[1]
            for pack in (*packs.kept, *packs.removed)
        ]
        rest = f"ep-{shorten_trace_id(trace_id)}-{max(numbers, default=0) + 1}"
        # With a published copy, it is a pack that the catalog lost.
        if not self._ports.artifacts.exists(get_published_pack_directory(rest)):
            self._ports.artifacts.remove(get_pack_directory(rest))


def _get_object(trace_id: str) -> AuditObject:
    return AuditObject(kind=AuditObjectKind.TRACE, object_id=trace_id)


def _get_evidence_directory(trace_id: str) -> PurePosixPath:
    return get_ingest_report_path(trace_id).parent


def _check_no_job_runs(jobs: Sequence[Job]) -> None:
    numbers = ", ".join(
        str(job.job_id) for job in jobs if job.state is JobState.RUNNING
    )
    if numbers:
        raise ConflictError(
            f"the trace has jobs that run now: {numbers}; wait for their end, "
            "and run the command again"
        )


def _link_packs(
    kept: Sequence[CatalogedPack], removed: Sequence[CatalogedPack]
) -> list[CatalogedPack]:
    """Return the packs that stay, without a link to one that goes."""
    older = {pack.pack_id: pack.supersedes for pack in removed}
    linked = []
    for pack in kept:
        previous = pack.supersedes
        while previous in older:
            previous = older[previous]
        linked.append(pack.model_copy(update={"supersedes": previous}))
    return linked
