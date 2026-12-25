"""Stage S8: decode the messages of one Procedure Instance in full."""

from psim_core.decoding.ports.for_decoding_message_details import (
    ForDecodingMessageDetails,
)
from psim_core.model.artifact_paths import get_message_detail_path
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class RunDetailPassUseCase:
    """Store a message detail for each message that a step is bound to."""

    def __init__(
        self,
        decoder: ForDecodingMessageDetails,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
    ) -> None:
        """Take the three ports that the stage needs."""
        self._decoder = decoder
        self._entries = entries
        self._artifacts = artifacts

    def execute(self, instance_id: str) -> int:
        """Decode the messages that have no detail yet.

        Returns:
            The number of new message details.

        Raises:
            NotFoundError: The catalog does not have the instance.
            ToolError: The decoder failed. The details that it returned
                before the failure stay in the store.
        """
        manifest = self._entries.retrieve_instance_manifest(instance_id)
        trace_id = manifest.inputs.trace_id
        paths = {
            key: get_message_detail_path(trace_id, manifest.manifest_id, key)
            for key in self._entries.retrieve_bound_keys(instance_id)
        }
        missing = [
            key
            for key, path in paths.items()
            if not self._artifacts.exists(path)
        ]
        if not missing:
            return 0
        count = 0
        for detail in self._decoder.decode(manifest, missing):
            path = get_message_detail_path(
                trace_id, manifest.manifest_id, detail.key
            )
            self._artifacts.store(path, detail.to_json())
            count += 1
        return count
