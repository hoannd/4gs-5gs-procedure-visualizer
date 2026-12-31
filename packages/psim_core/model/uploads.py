"""Files that a user sends in parts, before S1 reads them (B.7.3)."""

from typing import Annotated, Final

from pydantic import AfterValidator, Field
from pydantic_core import PydanticCustomError

from psim_core.model.contract import Contract, Count
from psim_core.model.identifiers import SHA256Hex

UploadId = Annotated[str, Field(pattern=r"^up-[0-9a-f]{32}$")]

# Limit of the usual file systems, in bytes.
_NAME_LIMIT: Final = 255


def _check_file_name(name: str) -> str:
    if (
        not name.isprintable()
        or name.startswith(".")
        or "/" in name
        or "\\" in name
        or not 0 < len(name.encode(errors="replace")) <= _NAME_LIMIT
    ):
        raise PydanticCustomError("file_name", "this is not a plain file name")
    return name


FileName = Annotated[str, AfterValidator(_check_file_name)]


class UploadRequest(Contract):
    """What the client says about a file before it sends the data."""

    name: FileName
    size: int = Field(gt=0)
    sha256: SHA256Hex


class DiskSpace(Contract):
    """The space of the disk that holds the traces, in bytes."""

    free: Count
    # What PSIM could use if the disk were empty.
    total: Count


class Upload(Contract):
    """A file in the waiting directory of the Trace Vault."""

    upload_id: UploadId
    name: FileName
    size: int = Field(gt=0)
    received: Count
    # All data is there and has the right hash. After a crash, an upload can
    # have all bytes and not be complete: an empty part then completes it.
    complete: bool
