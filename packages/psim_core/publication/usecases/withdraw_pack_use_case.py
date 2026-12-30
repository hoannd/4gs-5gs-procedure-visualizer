"""Take a pack away from the viewers (SAD C.8.6)."""

from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller, check_reason
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.pack_withdrawer import (
    PackWithdrawal,
    PackWithdrawer,
)


class WithdrawPackUseCase:
    """Ask the policy, write the event, and withdraw the pack.

    A withdrawal that stopped in the middle continues with the same command.
    """

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
    ) -> None:
        """Take the catalog, the store with the publish root and the policy."""
        self._withdrawer = PackWithdrawer(entries, artifacts)
        self._guard = guard

    def execute(
        self, pack_id: str, reason: str, caller: Caller
    ) -> PackWithdrawal:
        """Withdraw one pack.

        The older pack that it had replaced is the published one again.

        Raises:
            AccessDeniedError: No role of the caller allows it.
            NotFoundError: The catalog does not know the pack.
            InputDataError: The pack was never published, or the audit log
                cannot take the reason.
        """
        target = AuditObject(kind=AuditObjectKind.PACK, object_id=pack_id)
        requester = self._guard.check(caller, Action.WITHDRAW_PACK, target)
        text = check_reason(reason)
        return self._withdrawer.withdraw(
            pack_id,
            lambda pack: self._guard.record(
                requester,
                Action.WITHDRAW_PACK,
                target,
                reason=text,
                details={"privacy_profile": pack.privacy_profile.value},
            ),
        )
