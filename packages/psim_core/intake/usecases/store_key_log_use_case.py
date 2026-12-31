"""Take the key log of a lab trace (SAD C.3.9, ADR-PSIM-035)."""

from psim_core.model import KeyReference
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject
from psim_core.model.decode_manifest import build_key_log_scope
from psim_core.model.errors import InputDataError
from psim_core.model.jobs import Requester
from psim_core.model.key_log import read_secret_labels
from psim_core.model.vocabulary import AuditObjectKind, KeyKind, TraceClass
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import check_not_purged
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_keys import ForStoringKeys


class StoreKeyLogUseCase:
    """Keep a key log for one trace, and write an audit event.

    Before release R2, the store does not encrypt. So a real trace gets no
    key (SAD G.4.2).
    """

    def __init__(
        self,
        keys: ForStoringKeys,
        entries: ForStoringCatalogEntries,
        guard: AccessGuard,
    ) -> None:
        """Take the store of the values, the catalog and the audit log."""
        self._keys = keys
        self._entries = entries
        self._guard = guard

    def execute(
        self, trace_id: str, key_id: str, key_log: bytes, requester: Requester
    ) -> int:
        """Store the key log under the ID that the person chose.

        To store the same key log again has no effect but an event.

        Returns:
            The number of connections for which the file has a secret.

        Raises:
            NotFoundError: The catalog does not have the trace.
            InputDataError: The trace is not from the lab, or the file is no
                key log.
            ConflictError: The ID belongs to another key, or the trace is
                deleted.
        """
        trace = self._entries.retrieve_trace(trace_id)
        check_not_purged(trace)
        if trace.trace_class is not TraceClass.LAB:
            raise InputDataError(
                "this version takes keys of lab traces only, because its "
                "key store does not encrypt"
            )
        secrets = read_secret_labels(key_log)
        # The model checks the form of the ID before a file has its name.
        reference = KeyReference(
            key_id=key_id,
            kind=KeyKind.TLS_KEYLOG,
            scope=build_key_log_scope(trace_id),
        )
        self._entries.store_key_reference(reference)
        self._keys.store(key_id, key_log)
        self._guard.record(
            requester,
            Action.MANAGE_KEYS,
            AuditObject(kind=AuditObjectKind.KEY, object_id=key_id),
            details={"kind": str(KeyKind.TLS_KEYLOG), "trace": trace_id},
        )
        return len(secrets)
