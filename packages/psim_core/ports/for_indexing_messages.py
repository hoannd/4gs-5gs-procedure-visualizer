"""Port to the Message Index."""

from collections.abc import Iterable
from typing import Protocol

from psim_core.model import DecodeManifest, MessageKey, MessageRecord


class ForIndexingMessages(Protocol):
    """Write and read the Message Records of one Decode Manifest."""

    def store(
        self, manifest: DecodeManifest, records: Iterable[MessageRecord]
    ) -> int:
        """Write the index in one operation and return its size."""
        ...

    def retrieve(
        self,
        manifest: DecodeManifest,
        keys: Iterable[MessageKey] | None = None,
    ) -> Iterable[MessageRecord]:
        """Return the records in the order of the trace.

        Args:
            manifest: The manifest that made the index.
            keys: The records to return. None means all records.

        Raises:
            NotFoundError: The manifest has no index.
        """
        ...
