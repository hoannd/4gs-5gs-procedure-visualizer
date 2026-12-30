"""Tell how much of an upload is there."""

from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.uploads import Upload
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard


class ReadUploadUseCase:
    """Let a client continue an upload after a break."""

    def __init__(self, uploads: ForStoringUploads, guard: AccessGuard) -> None:
        """Take the uploads and the policy."""
        self._uploads = uploads
        self._guard = guard

    def execute(self, upload_id: str, caller: Caller) -> Upload:
        """Return the state of an upload.

        Raises:
            AccessDeniedError: The caller may not send files.
            NotFoundError: The upload does not exist.
        """
        target = AuditObject(kind=AuditObjectKind.UPLOAD, object_id=upload_id)
        self._guard.check(caller, Action.UPLOAD_TRACE, target)
        return self._uploads.retrieve(upload_id)
