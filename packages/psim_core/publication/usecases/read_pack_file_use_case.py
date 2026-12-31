"""Read a pack from the Evidence Store (SAD C.9.3, ADR-PSIM-067)."""

from pathlib import PurePosixPath

from psim_core.model import EvidencePack
from psim_core.model.access import Action
from psim_core.model.artifact_paths import PACK_FILE, get_pack_directory
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import NotFoundError
from psim_core.model.vocabulary import (
    AuditObjectKind,
    PackStatus,
    PrivacyProfile,
)
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class ReadPackFileUseCase:
    """Give one file of a pack to a person of the Studio.

    The reviewer looks at a pack here before the viewers see it. A pack with
    real values needs its own permission, and the audit log has each opening.
    """

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
    ) -> None:
        """Take the catalog, the Evidence Store and the policy."""
        self._entries = entries
        self._artifacts = artifacts
        self._guard = guard

    def execute(self, pack_id: str, path: str, caller: Caller) -> bytes:
        """Return the file. The audit log gets an event for `pack.json`.

        Raises:
            NotFoundError: There is no such pack or file, the pack is withdrawn,
                or the caller may not know that it exists.
            AccessDeniedError: No role of the caller allows it.
        """
        try:
            pack = self._entries.retrieve_pack(pack_id)
        except NotFoundError:
            raise NotFoundError(f"the catalog has no {pack_id}") from None
        is_raw = pack.privacy_profile is PrivacyProfile.RAW
        access = check_result(
            pack_id,
            lambda: self._entries.retrieve_manifest(pack.manifest_id),
            caller,
            Action.VIEW_RAW_PACK if is_raw else Action.VIEW_TRACE,
            self._guard,
            self._entries,
        )
        if pack.status is PackStatus.WITHDRAWN:
            raise NotFoundError(f"the catalog has no {pack_id}")
        directory = get_pack_directory(pack_id)
        summary = self._artifacts.retrieve(directory / PACK_FILE)
        if path == PACK_FILE:
            # A reader opens this file first, and needs it for the others.
            if is_raw:
                self._guard.record(
                    access.requester,
                    Action.VIEW_RAW_PACK,
                    AuditObject(kind=AuditObjectKind.PACK, object_id=pack_id),
                )
            return summary
        # The list also keeps a path out that leaves the directory.
        files = {item.path for item in EvidencePack.from_json(summary).files}
        if path not in files:
            raise NotFoundError(f"{pack_id} has no such file")
        return self._artifacts.retrieve(directory / PurePosixPath(path))
