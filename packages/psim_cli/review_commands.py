"""Commands `psim review`: send, show, return and approve bindings."""

from collections.abc import Mapping
from typing import Annotated, Final

import typer

from psim_adapters.pipeline_factory import (
    open_approve_use_case,
    open_read_review_use_case,
    open_return_use_case,
    open_submit_use_case,
)
from psim_cli.caller_options import PersonOption, build_caller
from psim_cli.content_options import (
    DEFAULT_CONTENT_DIRECTORY,
    ContentDirectory,
)
from psim_cli.stage_commands import (
    BuiltContentRevision,
    DataDirectory,
    InstanceArgument,
)
from psim_core.model.review import BindingReview
from psim_core.model.vocabulary import PrivacyProfile, ReviewCheck, Role
from psim_core.publication.usecases.approve_pack_use_case import (
    ApprovalRequest,
)
from psim_core.publication.usecases.read_review_use_case import ReviewSheet

app = typer.Typer(
    help="Review the bindings of an instance before `psim publish`.",
    no_args_is_help=True,
)

# Table C8-5.
_QUESTIONS: Final = {
    ReviewCheck.VARIANT: "Is the instance really this variant?",
    ReviewCheck.WEAK_BINDINGS: "Did you look at each step with weak evidence?",
    ReviewCheck.ROLES: "Has each role the correct node?",
    ReviewCheck.MISSING_PACKETS: "Are the reasons for no packet plausible?",
    ReviewCheck.NAS_ALGORITHMS: "Can you trust the NAS algorithms?",
    ReviewCheck.ANNOTATIONS: "Do the annotations agree with the trace?",
    ReviewCheck.PRIVACY_PROFILE: "Is the privacy profile right for the "
    "trace and its viewers?",
    ReviewCheck.OUTCOME: "Is the outcome plausible?",
}


@app.command()
def submit(
    data_dir: DataDirectory,
    instance_id: InstanceArgument,
    content_rev: BuiltContentRevision,
    person: PersonOption,
) -> None:
    """Send the bindings to the reviewer, and print the instance."""
    caller = build_caller(person, Role.TRACE_CUSTODIAN)
    with open_submit_use_case(data_dir) as use_case:
        result = use_case.execute(instance_id, content_rev, caller)
    typer.echo(result.identifier)
    if result.was_cached:
        typer.echo("the bindings wait for a review already", err=True)


@app.command()
def show(
    data_dir: DataDirectory,
    instance_id: InstanceArgument,
    content_rev: BuiltContentRevision,
    person: PersonOption,
) -> None:
    """Show the state of the review, and the facts for each question.

    `psim review approve --check` takes the word in front of a question.
    """
    caller = build_caller(person, Role.REVIEWER)
    with open_read_review_use_case(data_dir) as use_case:
        sheet = use_case.execute(instance_id, content_rev, caller)
    typer.echo(_describe_state(sheet.review))
    facts = _collect_facts(sheet)
    for check, question in _QUESTIONS.items():
        typer.echo(f"{check}: {question}")
        for fact in facts[check]:
            typer.echo(f"  {fact}")


@app.command("return")
def return_review(
    *,
    data_dir: DataDirectory,
    instance_id: InstanceArgument,
    content_rev: BuiltContentRevision,
    comment: Annotated[
        str,
        typer.Option(
            help="What the custodian must change. It stays in the audit log, "
            "so it must not name a subscriber."
        ),
    ],
    person: PersonOption,
) -> None:
    """Send the bindings back, and print the instance.

    A pack that is approved but not published cannot be published after that.
    """
    caller = build_caller(person, Role.REVIEWER)
    with open_return_use_case(data_dir) as use_case:
        review = use_case.execute(instance_id, content_rev, comment, caller)
    typer.echo(review.instance_id)


@app.command()
def approve(  # noqa: PLR0913 - one for each option
    *,
    data_dir: DataDirectory,
    instance_id: InstanceArgument,
    content_rev: BuiltContentRevision,
    check: Annotated[
        list[ReviewCheck] | None,
        typer.Option(
            help="Question of `psim review show` that you answered with yes. "
            "Repeat it for all eight."
        ),
    ] = None,
    confirm: Annotated[
        list[str] | None,
        typer.Option(
            metavar="STEP",
            help="Step with a weak binding or a conflict of roles that you "
            "looked at, such as 4g/3a/main/s2. Repeat it for more.",
        ),
    ] = None,
    privacy_profile: Annotated[
        PrivacyProfile,
        typer.Option(
            help="`raw` keeps the real identifiers. Nobody can publish such "
            "a pack, and only people with the permission `raw` open it."
        ),
    ] = PrivacyProfile.PSEUDONYMIZED,
    reason: Annotated[
        str | None,
        typer.Option(
            help="Why the pack must be `raw`. It stays in the audit log, so "
            "it must not name a subscriber."
        ),
    ] = None,
    person: PersonOption,
    content_dir: ContentDirectory = DEFAULT_CONTENT_DIRECTORY,
) -> None:
    """Close the pack, and print its ID for `psim publish`."""
    request = ApprovalRequest(
        instance_id=instance_id,
        content_rev=content_rev,
        checks=frozenset(check or ()),
        confirmed_steps=frozenset(confirm or ()),
        privacy_profile=privacy_profile,
        raw_reason=reason,
    )
    caller = build_caller(
        person,
        Role.REVIEWER,
        raw_permission=privacy_profile is PrivacyProfile.RAW,
    )
    with open_approve_use_case(data_dir, content_dir) as use_case:
        result = use_case.execute(request, caller)
    typer.echo(result.identifier)
    if result.was_cached:
        typer.echo("the bindings are approved already", err=True)


def _describe_state(review: BindingReview | None) -> str:
    if review is None:
        return "draft: nobody sent the bindings to the reviewer"
    text = f"{review.state}: prepared by {review.prepared_by.label}"
    if review.decided_by is not None:
        text += f", decided by {review.decided_by.label}"
    if review.comment is not None:
        text += f": {review.comment}"
    return text


def _collect_facts(sheet: ReviewSheet) -> dict[ReviewCheck, list[str]]:
    instance = sheet.instance
    absent = ", ".join(instance.coverage.absent) or "none"
    return {
        ReviewCheck.VARIANT: [
            f"{instance.variant_key} {instance.confidence.score}",
            *(f"or {o.variant_key} {o.score}" for o in instance.alternatives),
        ],
        ReviewCheck.WEAK_BINDINGS: _list_pairs(sheet.steps_to_confirm),
        ReviewCheck.ROLES: _list_pairs(sheet.roles),
        ReviewCheck.MISSING_PACKETS: [
            *_list_pairs(sheet.missing_packets),
            f"interfaces not in the trace: {absent}",
        ],
        ReviewCheck.NAS_ALGORITHMS: [
            f"{item.context}: {item.ciphering}, from {item.source}"
            for item in sheet.nas_contexts
        ]
        or ["none"],
        ReviewCheck.ANNOTATIONS: ["none: this version has no annotations"],
        ReviewCheck.PRIVACY_PROFILE: [
            f"{sheet.privacy_profile}, or raw with --privacy-profile"
        ],
        ReviewCheck.OUTCOME: [instance.outcome],
    }


def _list_pairs(pairs: Mapping[str, str]) -> list[str]:
    return [f"{name}: {value}" for name, value in pairs.items()] or ["none"]
