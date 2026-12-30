"""Tell whether a person may read the published files."""

from typing import Final

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard

_PUBLISHED_FILES: Final = AuditObject(
    kind=AuditObjectKind.SYSTEM, object_id="published_files"
)


class CheckViewerAccessUseCase:
    """Choice B of table G1-3: only a known person reads the packs."""

    def __init__(self, guard: AccessGuard) -> None:
        """Take the policy."""
        self._guard = guard

    def execute(self, caller: Caller) -> None:
        """Return when the caller has a role. Reading makes no audit event.

        Raises:
            AccessDeniedError: The caller has no role of PSIM.
        """
        self._guard.check(caller, Action.VIEW_PUBLISHED_PACK, _PUBLISHED_FILES)
