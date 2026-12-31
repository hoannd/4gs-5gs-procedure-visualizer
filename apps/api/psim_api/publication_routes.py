"""Endpoints for the stages S7 to S9: bindings, reviews and packs (B7-3).

A change of the publish root is a job, because only the worker may write
there. The endpoint checks the decision first, so a person sees most errors
at once.
"""

from collections.abc import Mapping, Sequence
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import BaseModel, ConfigDict, Field

from psim_api.job_views import (
    PREFIX,
    JobStarter,
    JobView,
    StarterParameter,
)
from psim_api.paging import PageParameters
from psim_api.parameters import ContentRev
from psim_api.problems import Problem
from psim_api.services import CallerParameter, Services, ServicesParameter
from psim_core.binding.usecases.queue_binding_use_case import (
    QueueBindingUseCase,
)
from psim_core.model import Binding, ProcedureInstance
from psim_core.model.audit import Caller
from psim_core.model.catalog import CatalogedPack
from psim_core.model.identifiers import PackId
from psim_core.model.jobs import (
    ApproveDecision,
    DefaultDecision,
    PublishDecision,
    ReturnDecision,
    WithdrawDecision,
)
from psim_core.model.review import BindingReview, BindingSetId
from psim_core.model.run_records import NASContextReport
from psim_core.model.vocabulary import (
    PackStatus,
    PrivacyProfile,
    ReviewCheck,
    ReviewState,
)
from psim_core.publication.listed_pack import ListedPack
from psim_core.publication.usecases.list_packs_use_case import (
    ListPacksUseCase,
    PackQuery,
)
from psim_core.publication.usecases.list_reviews_use_case import (
    ListReviewsUseCase,
)
from psim_core.publication.usecases.queue_pack_decision_use_case import (
    QueuePackDecisionUseCase,
)
from psim_core.publication.usecases.queue_review_decision_use_case import (
    QueueReviewDecisionUseCase,
)
from psim_core.publication.usecases.read_pack_use_case import (
    ReadPackUseCase,
)
from psim_core.publication.usecases.read_review_use_case import (
    ReadReviewUseCase,
)
from psim_core.publication.usecases.submit_review_use_case import (
    SubmitReviewUseCase,
)

router = APIRouter(
    prefix=PREFIX,
    responses={"default": {"model": Problem, "description": "Problem"}},
)


class NewBindingSet(BaseModel):
    """The scenarios for the bindings."""

    model_config = ConfigDict(extra="forbid")

    # A build of the content. None means the one that the viewers see now.
    content_rev: ContentRev | None = None


class BindingSetView(BaseModel):
    """The bindings of an instance, and the facts for their review."""

    binding_set_id: str
    trace_id: str
    manifest_id: str
    instance: ProcedureInstance
    content_rev: str
    # None before the first submission.
    review: BindingReview | None
    # In the order of the steps of the variant.
    bindings: Sequence[Binding]
    # Step to the reason, for the steps that need a confirmation.
    steps_to_confirm: Mapping[str, str]
    # Lifeline to the node of the trace.
    roles: Mapping[str, str]
    # Step to the reason, for the steps without a packet.
    missing_packets: Mapping[str, str]
    nas_contexts: Sequence[NASContextReport]


class BindingSetLine(BaseModel):
    """A binding set in the list of the reviewer."""

    binding_set_id: str
    trace_id: str
    variant_key: str
    outcome: str
    review: BindingReview
    # Number of steps with a weak binding or a conflict of roles.
    steps_to_confirm: int


class BindingSetPage(BaseModel):
    """Some binding sets, the one that waits longest first."""

    items: Sequence[BindingSetLine]
    next_cursor: str | None


class BindingSetParameters(PageParameters):
    """Filters of the binding sets."""

    state: ReviewState = ReviewState.SUBMITTED


class ReturnedReview(BaseModel):
    """Why the bindings go back."""

    model_config = ConfigDict(extra="forbid")

    # The audit log keeps it, so it must not name a subscriber.
    comment: str


class Approval(BaseModel):
    """What the reviewer looked at."""

    model_config = ConfigDict(extra="forbid")

    # The questions with the answer yes. An approval needs all of them.
    checks: set[ReviewCheck]
    confirmed_steps: set[str] = Field(default_factory=set)
    privacy_profile: PrivacyProfile = PrivacyProfile.PSEUDONYMIZED
    # Only for `raw`. The audit log keeps it.
    raw_reason: str | None = None


class PackLine(BaseModel):
    """A pack, and how the viewers see it."""

    pack: CatalogedPack
    trace_id: str
    # None when the pack is withdrawn and its trace is deleted.
    variant_key: str | None
    outcome: str | None
    label: str | None
    # The variant shows this pack first.
    is_default: bool


class PackPage(BaseModel):
    """Some packs, the one with the last approval first."""

    items: Sequence[PackLine]
    next_cursor: str | None


class PackParameters(PageParameters):
    """Filters of the packs."""

    trace: str | None = None
    status: PackStatus | None = None


class NewPublication(BaseModel):
    """How the viewers see the pack."""

    model_config = ConfigDict(extra="forbid")

    label: str | None = None
    make_default: bool = False


class Withdrawal(BaseModel):
    """Why the pack must go."""

    model_config = ConfigDict(extra="forbid")

    # The audit log keeps it, so it must not name a subscriber.
    reason: str


@router.post(
    "/instances/{instance_id}/bindings", status_code=HTTPStatus.ACCEPTED
)
def create_bindings(
    caller: CallerParameter,
    instance_id: str,
    starter: StarterParameter,
    services: ServicesParameter,
    binding_set: NewBindingSet | None = None,
) -> JobView:
    """Queue S7. S8 follows by itself."""
    content_rev = binding_set.content_rev if binding_set else None
    return starter.start(
        lambda jobs: QueueBindingUseCase(
            jobs,
            services.content,
            services.entries,
            services.artifacts,
            services.guard,
        ).execute(instance_id, content_rev, caller)
    )


@router.get("/bindingsets")
def list_binding_sets(
    caller: CallerParameter,
    query: Annotated[BindingSetParameters, Query()],
    services: ServicesParameter,
) -> BindingSetPage:
    """Return the binding sets that a custodian sent to the reviewer."""
    use_case = ListReviewsUseCase(services.entries, services.guard)
    page = use_case.execute(query.state, query.build_page(), caller)
    return BindingSetPage(
        items=[
            BindingSetLine(
                binding_set_id=str(
                    BindingSetId(
                        item.review.instance_id, item.review.content_rev
                    )
                ),
                trace_id=item.trace_id,
                variant_key=item.instance.variant_key,
                outcome=item.instance.outcome,
                review=item.review,
                steps_to_confirm=len(item.steps_to_confirm),
            )
            for item in page.items
        ],
        next_cursor=page.next_cursor,
    )


@router.get("/bindingsets/{binding_set_id}")
def get_binding_set(
    caller: CallerParameter, binding_set_id: str, services: ServicesParameter
) -> BindingSetView:
    """Return the bindings, and the facts for each question of the review."""
    return _read_binding_set(
        BindingSetId.parse(binding_set_id), caller, services
    )


@router.post("/bindingsets/{binding_set_id}/submit")
def submit_binding_set(
    caller: CallerParameter, binding_set_id: str, services: ServicesParameter
) -> BindingSetView:
    """Send the bindings to the reviewer."""
    key = BindingSetId.parse(binding_set_id)
    SubmitReviewUseCase(
        services.content,
        services.entries,
        services.artifacts,
        services.guard,
        services.time,
    ).execute(key.instance_id, key.content_rev, caller)
    return _read_binding_set(key, caller, services)


@router.post(
    "/bindingsets/{binding_set_id}/return", status_code=HTTPStatus.ACCEPTED
)
def return_binding_set(
    caller: CallerParameter,
    binding_set_id: str,
    returned: ReturnedReview,
    starter: StarterParameter,
    services: ServicesParameter,
) -> JobView:
    """Queue S9 to send the bindings back to the custodian."""
    key = BindingSetId.parse(binding_set_id)
    decision = ReturnDecision(
        content_rev=key.content_rev, comment=returned.comment
    )
    return _decide_review(key, decision, caller, starter, services)


@router.post(
    "/bindingsets/{binding_set_id}/approve", status_code=HTTPStatus.ACCEPTED
)
def approve_binding_set(
    caller: CallerParameter,
    binding_set_id: str,
    approval: Approval,
    starter: StarterParameter,
    services: ServicesParameter,
) -> JobView:
    """Queue S9 to close the pack. The viewers do not see it yet."""
    key = BindingSetId.parse(binding_set_id)
    decision = ApproveDecision(
        content_rev=key.content_rev,
        checks=tuple(sorted(approval.checks)),
        confirmed_steps=tuple(sorted(approval.confirmed_steps)),
        privacy_profile=approval.privacy_profile,
        raw_reason=approval.raw_reason,
    )
    return _decide_review(key, decision, caller, starter, services)


@router.get("/packs")
def list_packs(
    caller: CallerParameter,
    query: Annotated[PackParameters, Query()],
    services: ServicesParameter,
) -> PackPage:
    """Return the packs of the visible traces, and all published ones."""
    use_case = ListPacksUseCase(
        services.entries, services.artifacts, services.guard
    )
    page = use_case.execute(
        PackQuery(trace_id=query.trace, status=query.status),
        query.build_page(),
        caller,
    )
    return PackPage(
        items=[_build_pack_line(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.get("/packs/{pack_id}")
def get_pack(
    caller: CallerParameter, pack_id: PackId, services: ServicesParameter
) -> PackLine:
    """Return one pack, also when the viewers do not see it."""
    use_case = ReadPackUseCase(
        services.entries, services.artifacts, services.guard
    )
    return _build_pack_line(use_case.execute(pack_id, caller))


@router.post("/packs/{pack_id}/publish", status_code=HTTPStatus.ACCEPTED)
def publish_pack(
    caller: CallerParameter,
    pack_id: PackId,
    starter: StarterParameter,
    services: ServicesParameter,
    publication: NewPublication | None = None,
) -> JobView:
    """Queue S9 to show an approved pack to the viewers."""
    choices = publication or NewPublication()
    decision = PublishDecision(
        pack_id=pack_id, label=choices.label, make_default=choices.make_default
    )
    return _decide_pack(decision, caller, starter, services)


@router.post("/packs/{pack_id}/withdraw", status_code=HTTPStatus.ACCEPTED)
def withdraw_pack(
    caller: CallerParameter,
    pack_id: PackId,
    withdrawal: Withdrawal,
    starter: StarterParameter,
    services: ServicesParameter,
) -> JobView:
    """Queue S9 to take a pack away from the viewers."""
    decision = WithdrawDecision(pack_id=pack_id, reason=withdrawal.reason)
    return _decide_pack(decision, caller, starter, services)


@router.post("/packs/{pack_id}/default", status_code=HTTPStatus.ACCEPTED)
def set_default_pack(
    caller: CallerParameter,
    pack_id: PackId,
    starter: StarterParameter,
    services: ServicesParameter,
) -> JobView:
    """Queue S9 to show this pack first in its variant."""
    return _decide_pack(
        DefaultDecision(pack_id=pack_id), caller, starter, services
    )


def _build_pack_line(item: ListedPack) -> PackLine:
    return PackLine(
        pack=item.pack,
        trace_id=item.trace_id,
        variant_key=item.variant_key,
        outcome=item.outcome,
        label=item.label,
        is_default=item.is_default,
    )


def _read_binding_set(
    key: BindingSetId, caller: Caller, services: Services
) -> BindingSetView:
    sheet = ReadReviewUseCase(
        services.content, services.entries, services.artifacts, services.guard
    ).execute(key.instance_id, key.content_rev, caller)
    return BindingSetView(
        binding_set_id=str(key),
        trace_id=sheet.manifest.inputs.trace_id,
        manifest_id=sheet.manifest.manifest_id,
        instance=sheet.instance,
        content_rev=key.content_rev,
        review=sheet.review,
        bindings=sheet.bindings,
        steps_to_confirm=sheet.steps_to_confirm,
        roles=sheet.roles,
        missing_packets=sheet.missing_packets,
        nas_contexts=sheet.nas_contexts,
    )


def _decide_review(
    key: BindingSetId,
    decision: ReturnDecision | ApproveDecision,
    caller: Caller,
    starter: JobStarter,
    services: Services,
) -> JobView:
    return starter.start(
        lambda jobs: QueueReviewDecisionUseCase(
            jobs,
            services.content,
            services.entries,
            services.artifacts,
            services.guard,
        ).execute(key.instance_id, decision, caller)
    )


def _decide_pack(
    decision: PublishDecision | WithdrawDecision | DefaultDecision,
    caller: Caller,
    starter: JobStarter,
    services: Services,
) -> JobView:
    return starter.start(
        lambda jobs: QueuePackDecisionUseCase(
            jobs, services.entries, services.artifacts, services.guard
        ).execute(decision, caller)
    )
