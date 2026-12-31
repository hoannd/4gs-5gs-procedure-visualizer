"""Port to the waiting directory of the Trace Vault."""

from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Protocol

from psim_core.model.uploads import DiskSpace, Upload, UploadRequest


class ForStoringUploads(Protocol):
    """Collect the parts of uploaded files until S1 reads them.

    Each method with an `upload_id` raises NotFoundError when the upload is
    missing.
    """

    def create(self, request: UploadRequest) -> Upload:
        """Start an upload that has no data yet."""
        ...

    def append(self, upload_id: str, offset: int, data: bytes) -> Upload:
        """Add a part that starts at `offset`.

        Raises:
            ConflictError: The upload does not end at `offset`, or another
                part arrives at this moment.
            InputDataError: The part is too long, or the complete file has
                another hash. The upload is then empty again.
        """
        ...

    def retrieve(self, upload_id: str) -> Upload:
        """Return the state of an upload."""
        ...

    def retrieve_file(self, upload_id: str) -> Path:
        """Return the complete file under its own name.

        Raises:
            ConflictError: The upload is not complete.
        """
        ...

    def remove(self, upload_id: str) -> None:
        """Delete an upload. A missing upload is not an error."""
        ...

    def retrieve_idle(self, since: datetime) -> Sequence[str]:
        """Return the uploads that got no data after `since`, by their IDs."""
        ...

    def measure_space(self) -> DiskSpace:
        """Return the space of the disk with the uploads."""
        ...

    def is_writable(self) -> bool:
        """Tell whether the waiting directory can take a new file."""
        ...
