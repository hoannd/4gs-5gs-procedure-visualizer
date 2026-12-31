"""Start the upload of one file."""

from psim_core.intake.disk_reserve import check_disk_space
from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import InputDataError
from psim_core.model.uploads import Upload, UploadRequest
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard


class StartUploadUseCase:
    """Make an upload that has no data yet."""

    def __init__(
        self, uploads: ForStoringUploads, guard: AccessGuard, size_limit: int
    ) -> None:
        """Take the uploads, the policy and the largest size in bytes."""
        self._uploads = uploads
        self._guard = guard
        self._size_limit = size_limit

    def execute(self, request: UploadRequest, caller: Caller) -> Upload:
        """Return the new upload.

        Raises:
            AccessDeniedError: The caller may not send files.
            InputDataError: The file is too large.
            StorageFullError: The file would take the reserve of the disk.
        """
        # A file name is text of the user, so the audit log does not get it.
        target = AuditObject(kind=AuditObjectKind.UPLOAD, object_id="new")
        self._guard.check(caller, Action.UPLOAD_TRACE, target)
        if request.size > self._size_limit:
            raise InputDataError(
                f"the limit of one file is {self._size_limit} bytes"
            )
        check_disk_space(self._uploads.measure_space(), request.size)
        return self._uploads.create(request)
