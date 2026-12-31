"""Show one pack, with what the viewers see of it."""

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import NotFoundError
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.listed_pack import ListedPack, PackLister
from psim_core.publication.publication_pointers import PublicationPointers


class ReadPackUseCase:
    """Return one line of the list of the packs."""

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
    ) -> None:
        """Take the catalog, the store with the publish root and the policy."""
        self._entries = entries
        self._pointers = PublicationPointers(artifacts)
        self._guard = guard

    def execute(self, pack_id: str, caller: Caller) -> ListedPack:
        """Return the pack, also when the viewers do not see it.

        Raises:
            NotFoundError: The pack does not exist, or the caller may not know
                that it exists.
            AccessDeniedError: No role of the caller works with packs.
        """
        self._guard.check(
            caller,
            Action.LIST_TRACES,
            AuditObject(kind=AuditObjectKind.PACK, object_id=pack_id),
        )
        missing = NotFoundError(f"the catalog has no {pack_id}")
        try:
            pack = self._entries.retrieve_pack(pack_id)
        except NotFoundError:
            raise missing from None
        trace = self._entries.retrieve_trace(
            self._entries.retrieve_pack_trace(pack_id)
        )
        lister = PackLister(self._entries, self._pointers.read_index(), caller)
        found = lister.describe(trace, [pack])
        if not found:
            raise missing
        return found[0]
