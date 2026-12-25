"""Port to the program that deciphers NAS messages."""

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

from psim_core.model import DecodeManifest
from psim_core.model.run_records import NASContextReport


class ForDecipheringNASMessages(Protocol):
    """Run the NAS part of the stage Decipher (S3)."""

    def decipher(
        self, manifest: DecodeManifest, source: Path, target: Path
    ) -> Sequence[NASContextReport]:
        """Write the derived trace and report each security context.

        The derived trace has the same frames in the same order.

        Args:
            manifest: The declared algorithms and the IDs of the keys.
            source: The merged trace.
            target: The file to write. It does not exist yet.

        Raises:
            ToolError: The program failed.
        """
        ...
