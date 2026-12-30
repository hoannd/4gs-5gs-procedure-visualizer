"""Show one Procedure Instance."""

from psim_core.model import ProcedureInstance
from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class ReadInstanceUseCase:
    """Return an instance to a person who may see its trace."""

    def __init__(
        self, entries: ForStoringCatalogEntries, guard: AccessGuard
    ) -> None:
        """Take the catalog and the policy."""
        self._entries = entries
        self._guard = guard

    def execute(self, instance_id: str, caller: Caller) -> ProcedureInstance:
        """Return the instance.

        Raises:
            NotFoundError: The instance does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
        """
        check_result(
            instance_id,
            lambda: self._entries.retrieve_instance_manifest(instance_id),
            caller,
            Action.VIEW_TRACE,
            self._guard,
            self._entries,
        )
        return self._entries.retrieve_instance(instance_id)
