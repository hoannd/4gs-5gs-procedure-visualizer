"""Remember who sent a trace."""

from psim_core.model.access import Action, TracePerson
from psim_core.model.audit import AuditObject
from psim_core.model.jobs import Requester
from psim_core.model.vocabulary import AuditObjectKind, Role
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class RecordUploaderUseCase:
    """Make the uploader a custodian of the trace that S1 stored.

    S1 itself gives the same result for the same files, whoever sends them.
    So the person is not a part of S1. Two people who send the same packets
    are both on the list.
    """

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        guard: AccessGuard,
        time: ForReadingTime,
    ) -> None:
        """Take the catalog, the audit log and the clock."""
        self._entries = entries
        self._guard = guard
        self._time = time

    def execute(
        self, trace_id: str, requester: Requester, file_count: int
    ) -> None:
        """Store the person, then the audit event of the upload.

        A job that runs again can write the event again, but never loses it.

        Raises:
            NotFoundError: The catalog does not have the trace.
            TemporaryError: The database cannot take the data now.
        """
        self._entries.store_trace_person(
            trace_id,
            TracePerson(
                subject=requester.subject,
                name=requester.name,
                role=Role.TRACE_CUSTODIAN,
                since=self._time.read(),
            ),
        )
        self._guard.record(
            requester,
            Action.UPLOAD_TRACE,
            AuditObject(kind=AuditObjectKind.TRACE, object_id=trace_id),
            details={"files": file_count},
        )
