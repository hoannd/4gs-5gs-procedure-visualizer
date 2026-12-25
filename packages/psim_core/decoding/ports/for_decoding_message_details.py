"""Port to the program that runs the Detail pass."""

from collections.abc import Iterable
from typing import Protocol

from psim_core.model import DecodeManifest, MessageDetail, MessageKey


class ForDecodingMessageDetails(Protocol):
    """Run the Detail pass (stage S8)."""

    def decode(
        self, manifest: DecodeManifest, keys: Iterable[MessageKey]
    ) -> Iterable[MessageDetail]:
        """Return the protocol tree and the bytes of each message.

        Raises:
            ToolError: The decoder failed.
        """
        ...
