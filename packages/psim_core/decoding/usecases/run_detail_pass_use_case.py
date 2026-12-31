"""Stage S8: decode some messages in full, such as those of an instance."""

from collections.abc import Iterable
from pathlib import PurePosixPath

from psim_core.decoding.ports.for_decoding_message_details import (
    ForDecodingMessageDetails,
)
from psim_core.decoding.spec_matcher import SpecMatcher
from psim_core.model import DecodeManifest, MessageDetail, MessageKey
from psim_core.model.artifact_paths import get_message_detail_path
from psim_core.model.identifiers import parse_message_key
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
        matcher: SpecMatcher,
    ) -> None:
        """Take the ports of the stage, and what knows the spec catalog."""
        self._decoder = decoder
        self._entries = entries
        self._artifacts = artifacts
        self._matcher = matcher

    def execute(self, instance_id: str) -> int:
        """Decode the bound messages, and the messages around them.

        Returns:
            The number of new message details.

        Raises:
            NotFoundError: The catalog does not have the instance.
            ToolError: The decoder failed. The details that it returned
                before the failure stay in the store.
        """
        manifest = self._entries.retrieve_instance_manifest(instance_id)
        keys = set(self._entries.retrieve_bound_keys(instance_id))
        count = self._decode(manifest, sorted(keys, key=parse_message_key))
        # The popup shows a nested message inside the message around it, so
        # the pack needs that message too (C.8.6).
        level = keys
        while level:
            level = self._list_parents(manifest, level) - keys
            keys |= level
            count += self._decode(
                manifest, sorted(level, key=parse_message_key)
            )
        return count

    def _list_parents(
        self, manifest: DecodeManifest, keys: Iterable[MessageKey]
    ) -> set[MessageKey]:
        details = (
            MessageDetail.from_json(
                self._artifacts.retrieve(
                    get_message_detail_path(
                        manifest.inputs.trace_id, manifest.manifest_id, key
                    )
                )
            )
            for key in keys
        )
        return {item.parent for item in details if item.parent is not None}

    def execute_keys(self, manifest_id: str, keys: Iterable[MessageKey]) -> int:
        """Decode the given messages that have no detail yet.

        A detail that is there already gets the IEs of the present catalog.

        Returns:
            The number of new message details.

        Raises:
            NotFoundError: The manifest or a message does not exist.
            ToolError: The decoder failed.
        """
        return self._decode(self._entries.retrieve_manifest(manifest_id), keys)

    def _decode(
        self, manifest: DecodeManifest, keys: Iterable[MessageKey]
    ) -> int:
        trace_id = manifest.inputs.trace_id
        paths = {
            key: get_message_detail_path(trace_id, manifest.manifest_id, key)
            for key in keys
        }
        missing = []
        for key, path in paths.items():
            if self._artifacts.exists(path):
                self._match_again(path)
            else:
                missing.append(key)
        if not missing:
            return 0
        count = 0
        for detail in self._decoder.decode(manifest, missing):
            path = get_message_detail_path(
                trace_id, manifest.manifest_id, detail.key
            )
            self._artifacts.store(path, self._matcher.match(detail).to_json())
            count += 1
        return count

    def _match_again(self, path: PurePosixPath) -> None:
        """Change a stored detail only if the catalog gives other IEs.

        The catalog is not a part of the manifest, so a change of it does not
        make S8 decode the message again.
        """
        stored = MessageDetail.from_json(self._artifacts.retrieve(path))
        matched = self._matcher.match(stored)
        if matched is not stored:
            self._artifacts.store(path, matched.to_json())
