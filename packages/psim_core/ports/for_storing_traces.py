"""Port to the Trace Vault."""

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol


class ForStoringTraces(Protocol):
    """Keep the uploaded, the merged and the derived files of each trace.

    A stored file never changes. To store a trace again has no effect.
    """

    def store(
        self, trace_id: str, merged: Path, originals: Sequence[Path]
    ) -> None:
        """Copy the merged file and the uploaded files into the vault.

        Raises:
            InputDataError: Two uploaded files have the same name.
        """
        ...

    def store_derived(
        self, trace_id: str, manifest_id: str, derived: Path
    ) -> None:
        """Copy the trace that S3 made under one Decode Manifest.

        Raises:
            NotFoundError: The vault does not have this trace.
        """
        ...

    def retrieve(self, trace_id: str) -> Path:
        """Return the merged file. The caller only reads it.

        Raises:
            NotFoundError: The vault does not have this trace.
        """
        ...

    def retrieve_derived(self, trace_id: str, manifest_id: str) -> Path:
        """Return the derived file. The caller only reads it.

        Raises:
            NotFoundError: The vault does not have this file.
        """
        ...

    def exists(self, trace_id: str) -> bool:
        """Tell whether the vault has the trace."""
        ...

    def remove(self, trace_id: str) -> None:
        """Delete all files of a trace. A missing trace is not an error."""
        ...
