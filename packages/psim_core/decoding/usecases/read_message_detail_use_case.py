"""Show a message before it is in a pack (SAD table B7-3)."""

from psim_core.model.access import Action
from psim_core.model.artifact_paths import get_message_detail_path
from psim_core.model.audit import Caller
from psim_core.model.errors import NotFoundError
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_manifest
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class ReadMessageDetailUseCase:
    """Return the file of S8 with the real values of the trace.

    The people who bind and review see the same values in the timeline of the
    UE. The privacy filter runs later, when a pack is closed.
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

    def execute(
        self, manifest_id: str, message_key: str, caller: Caller
    ) -> bytes:
        """Return the message detail as JSON.

        Raises:
            NotFoundError: The manifest does not exist, or the caller may not
                know that it exists. Or S8 did not read this message, because
                no step has it.
            AccessDeniedError: No role of the caller allows it.
        """
        access = check_manifest(
            manifest_id, caller, Action.VIEW_TRACE, self._guard, self._entries
        )
        path = get_message_detail_path(
            access.manifest.inputs.trace_id, manifest_id, message_key
        )
        try:
            return self._artifacts.retrieve(path)
        except NotFoundError:
            raise NotFoundError(
                f"{manifest_id} has no detail of message {message_key}"
            ) from None
