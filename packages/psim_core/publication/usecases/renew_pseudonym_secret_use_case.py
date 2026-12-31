"""Make a new secret in the place of a lost one (ADR-PSIM-054, P-2)."""

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject
from psim_core.model.errors import ConflictError, NotFoundError
from psim_core.model.jobs import Requester
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import check_not_purged
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.ports.for_storing_pseudonym_secrets import (
    ForStoringPseudonymSecrets,
)


class RenewPseudonymSecretUseCase:
    """Let a trace have false values again after its secret was lost."""

    def __init__(
        self,
        secrets: ForStoringPseudonymSecrets,
        entries: ForStoringCatalogEntries,
        guard: AccessGuard,
    ) -> None:
        """Take the store of the secrets, the catalog and the audit log."""
        self._secrets = secrets
        self._entries = entries
        self._guard = guard

    def execute(self, trace_id: str, reason: str, requester: Requester) -> None:
        """Make the secret, and write an audit event first.

        Raises:
            NotFoundError: The catalog does not have the trace.
            ConflictError: The trace still has its secret, or it is deleted.
        """
        check_not_purged(self._entries.retrieve_trace(trace_id))
        try:
            self._secrets.retrieve(trace_id)
        except NotFoundError:
            pass
        else:
            raise ConflictError(
                f"{trace_id} has its secret, so its packs agree"
            )
        # A secret without an event would look like the first one.
        self._guard.record(
            requester,
            Action.MANAGE_KEYS,
            AuditObject(kind=AuditObjectKind.TRACE, object_id=trace_id),
            reason=reason,
            details={"kind": "pseudonym_secret"},
        )
        self._secrets.create(trace_id)
