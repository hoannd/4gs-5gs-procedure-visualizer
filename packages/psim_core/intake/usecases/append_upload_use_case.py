"""Add a part to an upload."""

from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.uploads import Upload
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard


class AppendUploadUseCase:
    """Continue the upload of one file."""

    def __init__(self, uploads: ForStoringUploads, guard: AccessGuard) -> None:
        """Take the uploads and the policy."""
        self._uploads = uploads
        self._guard = guard

    def execute(
        self, upload_id: str, offset: int, data: bytes, caller: Caller
    ) -> Upload:
        """Return the upload with the new part.

        Raises:
            AccessDeniedError: The caller may not send files.
            NotFoundError: The upload does not exist.
            ConflictError: The upload does not end at `offset`.
            InputDataError: The part or the complete file is wrong.
        """
        target = AuditObject(kind=AuditObjectKind.UPLOAD, object_id=upload_id)
        self._guard.check(caller, Action.UPLOAD_TRACE, target)
        return self._uploads.append(upload_id, offset, data)
