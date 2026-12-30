"""Show a Decode Manifest and its current runs."""

from collections.abc import Callable
from typing import NamedTuple

from psim_core.model import CorrelationRun, DecodeManifest, DetectionRun
from psim_core.model.access import Action
from psim_core.model.audit import Caller
from psim_core.model.errors import NotFoundError
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_manifest
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class ManifestDetails(NamedTuple):
    """A manifest, and the runs whose UEs and instances the Studio lists."""

    manifest: DecodeManifest
    # None until the stage is complete.
    correlation: CorrelationRun | None
    detection: DetectionRun | None


class ReadManifestUseCase:
    """Return a manifest to a person who may run the pipeline."""

    def __init__(
        self, entries: ForStoringCatalogEntries, guard: AccessGuard
    ) -> None:
        """Take the catalog and the policy."""
        self._entries = entries
        self._guard = guard

    def execute(self, manifest_id: str, caller: Caller) -> ManifestDetails:
        """Return the manifest and its current runs.

        Raises:
            NotFoundError: The manifest does not exist, or the caller may not
                know that it exists.
            AccessDeniedError: No role of the caller allows it.
        """
        manifest, _ = check_manifest(
            manifest_id, caller, Action.RUN_PIPELINE, self._guard, self._entries
        )
        return ManifestDetails(
            manifest,
            _find(self._entries.retrieve_current_correlation, manifest_id),
            _find(self._entries.retrieve_current_detection, manifest_id),
        )


def _find[Run](retrieve: Callable[[str], Run], manifest_id: str) -> Run | None:
    try:
        return retrieve(manifest_id)
    except NotFoundError:
        return None
