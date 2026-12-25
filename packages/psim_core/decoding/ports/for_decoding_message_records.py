"""Port to the program that runs the Index pass."""

from collections.abc import Iterable
from typing import Protocol

from psim_core.model import DecodeManifest, MessageRecord


class ForDecodingMessageRecords(Protocol):
    """Run the Index pass (stage S4)."""

    def decode(self, manifest: DecodeManifest) -> Iterable[MessageRecord]:
        """Read the derived trace once and return a record for each PDU.

        Raises:
            ToolError: The decoder failed.
        """
        ...
