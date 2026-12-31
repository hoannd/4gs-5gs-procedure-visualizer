"""Stage S9, first part: approve the bindings and close their pack."""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Final, Self, TypeIs

from psim_core.model import Binding, DecodeManifest, Trace
from psim_core.model.access import Action
from psim_core.model.artifact_paths import (
    get_pack_directory,
    get_published_pack_directory,
)
from psim_core.model.audit import Caller, check_reason
from psim_core.model.catalog import CatalogedPack
from psim_core.model.errors import ConflictError, InputDataError, StateError
from psim_core.model.identifiers import parse_run_counter, shorten_trace_id
from psim_core.model.jobs import ApproveDecision, Requester
from psim_core.model.publication import check_committed
from psim_core.model.review import (
    BindingReview,
    ReviewPerson,
    get_binding_set_object,
)
from psim_core.model.vocabulary import (
    PackStatus,
    PrivacyProfile,
    ReviewCheck,
    ReviewState,
    ReviewStatus,
    TraceClass,
)
from psim_core.pipeline.stage_result import StageResult
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.binding_set import (
    BindingSet,
    BindingSetReader,
    find_newest_pack,
    find_review,
)
from psim_core.publication.pack_builder import PackContents, build_pack_files
from psim_core.publication.pack_files import write_pack_files
from psim_core.publication.pack_history import find_published_pack
from psim_core.publication.pack_privacy import PackPrivacy, check_texts
from psim_core.publication.publication_pointers import PUBLISH_ROOT

_PACK_VERSION: Final = 1


@dataclass(frozen=True, slots=True)
class ApprovalRequest:
    """What a reviewer approves, and what the reviewer looked at."""

    instance_id: str
    content_rev: str
    # The answered questions of table C8-5. An approval needs all of them.
    checks: frozenset[ReviewCheck]
    # The steps with a weak binding or a conflict of roles that the person
    # looked at.
    confirmed_steps: frozenset[str] = frozenset()
    privacy_profile: PrivacyProfile = PrivacyProfile.PSEUDONYMIZED
    # Why the pack must keep the real identifiers. Only for `raw`.
    raw_reason: str | None = None

    @classmethod
    def from_decision(cls, instance_id: str, decision: ApproveDecision) -> Self:
        """Take the approval out of a job."""
        return cls(
            instance_id=instance_id,
            content_rev=decision.content_rev,
            checks=frozenset(decision.checks),
            confirmed_steps=frozenset(decision.confirmed_steps),
            privacy_profile=decision.privacy_profile,
            raw_reason=decision.raw_reason,
        )


class ApprovePackUseCase:
    """Close the pack in the Evidence Store. The viewers do not see it yet.

    An approval that stopped in the middle continues with the same command,
    and keeps its first person and its first time.
    """

    def __init__(  # noqa: PLR0913 - one for each port
        self,
        *,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
        time: ForReadingTime,
        privacy: PackPrivacy,
    ) -> None:
        """Take the stores, the policy and the clock."""
        self._reader = BindingSetReader(content, entries, artifacts)
        self._entries = entries
        self._artifacts = artifacts
        self._guard = guard
        self._time = time
        self._privacy = privacy

    def execute(self, request: ApprovalRequest, caller: Caller) -> StageResult:
        """Approve bindings that a custodian sent.

        Returns:
            The `pack_id`.

        Raises:
            NotFoundError: The instance or the build does not exist, or the
                caller may not know that it exists.
            AccessDeniedError: No role of the caller allows it.
            StateError: Nobody sent the bindings, or they have another pack.
            InputDataError: A question has no answer, a weak binding is not
                confirmed, the trace is from a real network, or a real value
                would be in the pack.
            ConflictError: Somebody else changed the review.
        """
        manifest, requester = check_result(
            request.instance_id,
            lambda: self._entries.retrieve_instance_manifest(
                request.instance_id
            ),
            caller,
            Action.APPROVE_PACK,
            self._guard,
            self._entries,
        )
        trace = self._entries.retrieve_trace(manifest.inputs.trace_id)
        raw_reason = check_request(request, trace)
        if raw_reason is not None:
            # The separate permission of SAD G.1.2.
            check_result(
                request.instance_id,
                lambda: manifest,
                caller,
                Action.CHOOSE_RAW_PROFILE,
                self._guard,
                self._entries,
            )
        # The number of the pack is the next free one of the trace.
        with self._artifacts.lock(PUBLISH_ROOT):
            packs = self._entries.retrieve_packs(trace.trace_id)
            pack = find_newest_pack(
                packs, request.instance_id, request.content_rev
            )
            review = find_review(
                self._entries, request.instance_id, request.content_rev
            )
            if is_closed(pack, request):
                return StageResult(pack.pack_id, was_cached=True)
            review = check_review(review, pack)
            target = get_binding_set_object(
                request.instance_id, request.content_rev
            )
            self._guard.check_two_people(
                requester,
                review.prepared_by,
                review.decided_by or ReviewPerson.from_requester(requester),
                target,
            )
            material = self._reader.read(
                manifest, request.instance_id, request.content_rev
            )
            check_confirmations(material, request.confirmed_steps)
            # Before the decision, so that a refusal leaves the review open.
            material = self._filter(
                material,
                trace,
                packs,
                review.decided_by or ReviewPerson.from_requester(requester),
                review.prepared_by,
                request.privacy_profile,
            )
            if raw_reason is not None:
                self._guard.record(
                    requester,
                    Action.CHOOSE_RAW_PROFILE,
                    target,
                    reason=raw_reason,
                )
            # The review keeps the name of the person from here on.
            self._guard.claim_reviewer(requester)
            review = self._decide(review, request, requester)
            pack = self._close_pack(
                review,
                material,
                manifest,
                trace,
                packs,
                request.privacy_profile,
            )
            # Before the row of the pack, so a run that continues cannot lose
            # the event.
            self._guard.record(
                requester,
                Action.APPROVE_PACK,
                target,
                details={
                    "pack": pack.pack_id,
                    "self_approved": review.is_self_approved,
                    "privacy_profile": pack.privacy_profile.value,
                    "checks": len(request.checks),
                    "confirmed_steps": len(request.confirmed_steps),
                },
            )
            self._entries.store_pack(pack)
        return StageResult(pack.pack_id, was_cached=False)

    def _filter(  # noqa: PLR0913, PLR0917 - the parts of one pack
        self,
        material: BindingSet,
        trace: Trace,
        packs: Sequence[CatalogedPack],
        approver: ReviewPerson,
        preparer: ReviewPerson,
        profile: PrivacyProfile,
    ) -> BindingSet:
        """Return the bindings with the messages of this profile."""
        filtered = self._privacy.filter_messages(
            trace.trace_id,
            packs,
            material.instance,
            material.details,
            profile,
            material.list_server_names(),
        )
        safe = replace(
            material,
            details=filtered.details,
            server_names=filtered.server_names,
        )
        check_texts(
            filtered.scanner,
            {
                "prepared by": preparer.label,
                "approved by": approver.label,
                **{
                    f"node of {role}": node
                    for role, node in safe.find_roles().items()
                },
                **{
                    f"reason of {item.step_id}": item.reason
                    for item in safe.bindings
                },
                **{
                    f"nodes of {item.step_id}": " ".join(
                        f"{connection.client} {connection.server}"
                        for connection in item.hidden_connections
                    )
                    for item in safe.bindings
                },
                **{
                    f"server name {number}": name
                    for number, name in enumerate(safe.server_names.values())
                },
            },
        )
        return safe

    def _decide(
        self,
        review: BindingReview,
        request: ApprovalRequest,
        requester: Requester,
    ) -> BindingReview:
        if review.state is ReviewState.APPROVED:
            return review
        approved = BindingReview(
            instance_id=review.instance_id,
            content_rev=review.content_rev,
            state=ReviewState.APPROVED,
            prepared_by=review.prepared_by,
            submitted_at=review.submitted_at,
            decided_by=ReviewPerson.from_requester(requester),
            decided_at=self._time.read(),
            confirmed_steps=tuple(sorted(request.confirmed_steps)),
        )
        self._entries.store_review(approved, review)
        return approved

    def _close_pack(  # noqa: PLR0913, PLR0917 - the parts of one pack
        self,
        review: BindingReview,
        material: BindingSet,
        manifest: DecodeManifest,
        trace: Trace,
        packs: Sequence[CatalogedPack],
        profile: PrivacyProfile,
    ) -> CatalogedPack:
        """Write the files of the pack, and approve its bindings."""
        if review.decided_by is None or review.decided_at is None:
            raise ValueError("the review has no decision")
        approver = review.decided_by.label
        approved = [
            _approve_binding(item, approver) for item in material.bindings
        ]
        numbers = [parse_run_counter(item.pack_id)[1] for item in packs]
        pack = CatalogedPack(
            pack_id=f"ep-{shorten_trace_id(trace.trace_id)}"
            f"-{max(numbers, default=0) + 1}",
            instance_id=review.instance_id,
            content_rev=review.content_rev,
            manifest_id=manifest.manifest_id,
            schema_version=_PACK_VERSION,
            privacy_profile=profile,
            status=PackStatus.APPROVED,
            # Nobody can publish a raw pack, so it replaces nothing.
            supersedes=None
            if profile is PrivacyProfile.RAW
            else find_published_pack(self._entries, packs, material.instance),
            prepared_by=review.prepared_by.label,
            approved_by=approver,
            approved_at=review.decided_at,
        )
        files = build_pack_files(
            pack,
            PackContents(
                trace=trace,
                instance=material.instance,
                roles=material.find_roles(),
                bindings=approved,
                details=material.details,
                wireshark=manifest.inputs.tools.wireshark.version,
                server_names=material.server_names,
            ),
        )
        directory = get_pack_directory(pack.pack_id)
        # The catalog does not know this ID. A published pack with the ID
        # means that the catalog lost its rows, and the pack must stay.
        if self._artifacts.exists(get_published_pack_directory(pack.pack_id)):
            raise ConflictError(
                f"{pack.pack_id} is published, but the catalog does not know it"
            )
        # Without a published pack it is the rest of a run that stopped.
        self._artifacts.remove(directory)
        with self._artifacts.store_directory(directory) as staged:
            write_pack_files(staged, files)
        self._entries.store_bindings(approved)
        return pack


def check_request(request: ApprovalRequest, trace: Trace) -> str | None:
    """Check what the reviewer sent, and return the reason for `raw`.

    Raises:
        InputDataError: The request is not complete, or the trace is from a
            real network.
    """
    if trace.trace_class is not TraceClass.LAB:
        raise InputDataError(
            "the trace is from a real network, and this release publishes "
            "only packs of lab traces"
        )
    check_committed(request.content_rev)
    open_checks = [item for item in ReviewCheck if item not in request.checks]
    if open_checks:
        raise InputDataError(
            f"answer these questions of the review: {', '.join(open_checks)}"
        )
    if request.privacy_profile is PrivacyProfile.RAW:
        return check_reason(request.raw_reason or "", "reason for `raw`")
    if request.raw_reason is not None:
        raise InputDataError("only a raw pack needs a reason")
    return None


def is_closed(
    pack: CatalogedPack | None, request: ApprovalRequest
) -> TypeIs[CatalogedPack]:
    """Tell whether the newest pack of the bindings is what a person wants.

    Raises:
        StateError: The pack is there, but it is another one.
    """
    if pack is None or pack.status is PackStatus.WITHDRAWN:
        return False
    if pack.status is PackStatus.SUPERSEDED:
        raise StateError(
            f"these bindings are in {pack.pack_id}, which is {pack.status}"
        )
    if pack.privacy_profile is not request.privacy_profile:
        raise StateError(
            f"these bindings are in {pack.pack_id}, which is "
            f"{pack.privacy_profile}; return their review first"
        )
    return True


def check_review(
    review: BindingReview | None, pack: CatalogedPack | None
) -> BindingReview:
    """Return the review that this approval decides or continues.

    Raises:
        StateError: The bindings do not wait for an approval.
    """
    if review is None or review.state is ReviewState.RETURNED:
        raise StateError(
            "these bindings do not wait for a review, run `psim review submit`"
        )
    # An approved review without a pack is an approval that stopped.
    if review.state is ReviewState.APPROVED and pack is not None:
        raise StateError(
            f"{pack.pack_id} is withdrawn; its bindings need a new review, "
            "run `psim review submit`"
        )
    return review


def check_confirmations(
    material: BindingSet, confirmed: frozenset[str]
) -> None:
    """Check that the reviewer looked at each weak step.

    Raises:
        InputDataError: A step is unknown, or one is not confirmed.
    """
    unknown = confirmed - material.steps.keys()
    if unknown:
        raise InputDataError(f"no such step: {', '.join(sorted(unknown))}")
    missing = [
        f"{step_id} ({why})"
        for step_id, why in material.find_steps_to_confirm().items()
        if step_id not in confirmed
    ]
    if missing:
        raise InputDataError(
            "look at these steps with a weak binding or a conflict of "
            f"roles, and confirm them: {', '.join(missing)}"
        )


def _approve_binding(binding: Binding, approver: str) -> Binding:
    return binding.model_copy(
        update={
            "review_status": ReviewStatus.APPROVED,
            "reviewed_by": approver,
        }
    )
