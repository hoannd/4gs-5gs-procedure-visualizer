"""Port to the table of S6, the Procedure Instances."""

from collections.abc import Sequence
from typing import Protocol

from psim_core.model import DecodeManifest, DetectionRun, ProcedureInstance


class ForStoringInstances(Protocol):
    """Write the result of one detection."""

    def store(
        self,
        manifest: DecodeManifest,
        run: DetectionRun,
        instances: Sequence[ProcedureInstance],
    ) -> None:
        """Write the table and `detection.json` in one operation."""
        ...
