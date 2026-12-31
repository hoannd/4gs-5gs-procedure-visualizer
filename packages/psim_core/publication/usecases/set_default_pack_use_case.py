"""Choose the pack that a variant shows first (SAD C.8.6)."""

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import NotFoundError
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.pipeline.stage_result import StageResult
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.publication.evidence_index import set_default
from psim_core.publication.publication_pointers import (
    PUBLISH_ROOT,
    PublicationPointers,
)


class SetDefaultPackUseCase:
    """Change the default pack of a variant."""

    def __init__(
        self, artifacts: ForStoringArtifacts, guard: AccessGuard
    ) -> None:
        """Take the store with the publish root and the policy."""
        self._artifacts = artifacts
        self._guard = guard
        self._pointers = PublicationPointers(artifacts)

    def execute(self, pack_id: str, caller: Caller) -> StageResult:
        """Make a published pack the default of its variant.

        Raises:
            AccessDeniedError: No role of the caller allows it.
            NotFoundError: The pack is not published.
            InputDataError: A newer pack has replaced this one.
        """
        target = AuditObject(kind=AuditObjectKind.PACK, object_id=pack_id)
        requester = self._guard.check(caller, Action.SET_DEFAULT_PACK, target)
        with self._artifacts.lock(PUBLISH_ROOT):
            index = self._pointers.read_index()
            current = self._pointers.read_current()
            if index is None or current is None:
                raise NotFoundError(f"{pack_id} is not published")
            changed = set_default(index, pack_id)
            if self._pointers.shows(changed, current.content_rev):
                return StageResult(pack_id, was_cached=True)
            # First, so a run that stops here cannot lose the event.
            self._guard.record(requester, Action.SET_DEFAULT_PACK, target)
            self._pointers.move(changed, current.content_rev)
        return StageResult(pack_id, was_cached=False)
