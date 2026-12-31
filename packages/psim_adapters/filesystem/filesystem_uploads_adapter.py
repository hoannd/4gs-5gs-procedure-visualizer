"""Waiting directory of the Trace Vault on a local disk.

    <upload_id>/request.json    what the client said about the file
    <upload_id>/part            the data so far
    <upload_id>/complete/<name> the file, after its hash was checked

The container of the API sees only this directory of the vault (table B4-4).
"""

import errno
import fcntl
import hashlib
import os
import re
import shutil
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import datetime
from io import BufferedRandom
from pathlib import Path
from typing import Final
from uuid import uuid4

from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
    TemporaryError,
)
from psim_core.model.uploads import DiskSpace, Upload, UploadRequest

_UPLOAD_ID: Final = re.compile(r"up-[0-9a-f]{32}")
_REQUEST: Final = "request.json"
_PART: Final = "part"
_COMPLETE: Final = "complete"


class FilesystemUploadsAdapter:
    """Adapter of ForStoringUploads."""

    def __init__(self, root: Path) -> None:
        """Use the waiting directory, such as `/data/vault/incoming`."""
        self._root = root

    def create(self, request: UploadRequest) -> Upload:
        """Start an upload that has no data yet."""
        upload_id = f"up-{uuid4().hex}"
        directory = self._root / upload_id
        with _convert_errors():
            directory.mkdir(parents=True)
            (directory / _PART).touch()
            (directory / _REQUEST).write_bytes(request.to_json())
        return _describe(upload_id, request, 0, complete=False)

    def append(self, upload_id: str, offset: int, data: bytes) -> Upload:
        """Add a part that starts at `offset`."""
        directory, request = self._open(upload_id)
        if (directory / _COMPLETE).exists():
            raise ConflictError(f"{upload_id} is complete")
        with (
            _convert_errors(),
            (directory / _PART).open("r+b") as file,
            _lock(file, upload_id),
        ):
            received = file.seek(0, os.SEEK_END)
            if received != offset:
                raise ConflictError(
                    f"{upload_id} has {received} bytes, not {offset}"
                )
            if received + len(data) > request.size:
                raise InputDataError(
                    f"{upload_id} gets more than {request.size} bytes"
                )
            try:
                file.write(data)
                file.flush()
            except OSError:
                file.truncate(received)
                raise
            received += len(data)
            complete = received == request.size
            if complete:
                _complete(directory, file, request)
        return _describe(upload_id, request, received, complete=complete)

    def retrieve(self, upload_id: str) -> Upload:
        """Return the state of an upload."""
        directory, request = self._open(upload_id)
        if (directory / _COMPLETE / request.name).is_file():
            return _describe(upload_id, request, request.size, complete=True)
        received = (directory / _PART).stat().st_size
        return _describe(upload_id, request, received, complete=False)

    def retrieve_file(self, upload_id: str) -> Path:
        """Return the complete file under its own name."""
        directory, request = self._open(upload_id)
        file = directory / _COMPLETE / request.name
        if not file.is_file():
            raise ConflictError(f"{upload_id} is not complete")
        return file

    def remove(self, upload_id: str) -> None:
        """Delete an upload. A missing upload is not an error."""
        shutil.rmtree(self._resolve(upload_id), ignore_errors=True)

    def retrieve_idle(self, since: datetime) -> Sequence[str]:
        """Return the uploads that got no data after `since`, by their IDs."""
        if not self._root.is_dir():
            return []
        limit = since.timestamp()
        return sorted(
            directory.name
            for directory in self._root.iterdir()
            if _UPLOAD_ID.fullmatch(directory.name)
            and _read_last_change(directory) < limit
        )

    def measure_space(self) -> DiskSpace:
        """Return the space of the disk with the uploads."""
        disk = os.statvfs(self._root)
        # A disk can keep blocks for root, which PSIM never gets.
        used = disk.f_blocks - disk.f_bfree
        return DiskSpace(
            free=disk.f_bavail * disk.f_frsize,
            total=(used + disk.f_bavail) * disk.f_frsize,
        )

    def is_writable(self) -> bool:
        """Tell whether the waiting directory can take a new file."""
        return self._root.is_dir() and os.access(self._root, os.W_OK | os.X_OK)

    def _resolve(self, upload_id: str) -> Path:
        if not _UPLOAD_ID.fullmatch(upload_id):
            raise NotFoundError("there is no upload with this identifier")
        return self._root / upload_id

    def _open(self, upload_id: str) -> tuple[Path, UploadRequest]:
        directory = self._resolve(upload_id)
        try:
            data = (directory / _REQUEST).read_bytes()
        except FileNotFoundError:
            raise NotFoundError(f"there is no upload {upload_id}") from None
        return directory, UploadRequest.from_json(data)


def _read_last_change(directory: Path) -> float:
    """Return the time of the last byte. Now, for one that goes away."""
    try:
        return max(
            path.stat().st_mtime for path in (directory, *directory.rglob("*"))
        )
    except FileNotFoundError:
        return float("inf")


def _describe(
    upload_id: str, request: UploadRequest, received: int, *, complete: bool
) -> Upload:
    return Upload(
        upload_id=upload_id,
        name=request.name,
        size=request.size,
        received=received,
        complete=complete,
    )


def _complete(
    directory: Path, file: BufferedRandom, request: UploadRequest
) -> None:
    file.seek(0)
    if hashlib.file_digest(file, "sha256").hexdigest() != request.sha256:
        file.truncate(0)
        raise InputDataError(
            "the file has another SHA-256 than the client said, "
            "send it again from the start"
        )
    os.fsync(file.fileno())
    complete = directory / _COMPLETE
    complete.mkdir(exist_ok=True)
    (directory / _PART).rename(complete / request.name)


@contextmanager
def _lock(file: BufferedRandom, upload_id: str) -> Iterator[None]:
    try:
        fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise ConflictError(f"{upload_id} gets another part now") from None
    # Closing the file gives the lock back.
    yield


@contextmanager
def _convert_errors() -> Iterator[None]:
    try:
        yield
    except OSError as err:
        if err.errno in {errno.ENOSPC, errno.EDQUOT}:
            raise TemporaryError("the disk is full") from err
        raise
