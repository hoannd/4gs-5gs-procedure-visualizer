"""Show how well PSIM could read a trace."""

from psim_core.model import DecodeReport
from psim_core.model.access import Action
from psim_core.model.artifact_paths import (
    DECODE_REPORT_FILE,
    get_manifest_directory,
)
from psim_core.model.audit import Caller
from psim_core.model.errors import NotFoundError
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_manifest
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class ReadDecodeReportUseCase:
    """Return the Decode Report of a manifest."""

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

    def execute(self, manifest_id: str, caller: Caller) -> DecodeReport:
        """Return the report that S4 wrote.

        Raises:
            NotFoundError: The manifest does not exist, or the caller may not
                know that it exists. Or S4 is not complete.
            AccessDeniedError: No role of the caller allows it.
        """
        manifest, _ = check_manifest(
            manifest_id, caller, Action.RUN_PIPELINE, self._guard, self._entries
        )
        directory = get_manifest_directory(
            manifest.inputs.trace_id, manifest_id
        )
        try:
            data = self._artifacts.retrieve(directory / DECODE_REPORT_FILE)
        except NotFoundError:
            raise NotFoundError(
                f"{manifest_id} has no Decode Report yet"
            ) from None
        return DecodeReport.from_json(data)
