"""The review of a binding set (SAD C.8.5)."""

from typing import Self

from pydantic import AwareDatetime, Field, TypeAdapter, model_validator
from pydantic_core import PydanticCustomError, ValidationError

from psim_core.model.audit import AuditObject, Reason
from psim_core.model.contract import Contract, UniqueTuple
from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import InstanceId, StepId
from psim_core.model.jobs import Requester
from psim_core.model.vocabulary import AuditObjectKind, ReviewState


class ReviewPerson(Contract):
    """Who took a step of the review."""

    subject: str = Field(min_length=1)
    name: str | None = None

    @classmethod
    def from_requester(cls, requester: Requester) -> Self:
        """Take the person out of a permission."""
        return cls(subject=requester.subject, name=requester.name)

    @property
    def label(self) -> str:
        """Return the text that stands in a pack."""
        return self.name or self.subject

    def is_same(self, other: Self) -> bool:
        """Compare two people.

        The command line knows the login name only, and the API knows the
        subject too. So an equal name is the same person.
        """
        return self.subject == other.subject or self.label == other.label


class BindingReview(Contract):
    """The last review of the bindings of an instance to one content.

    The audit log has the steps before that.
    """

    instance_id: InstanceId
    content_rev: str
    state: ReviewState
    prepared_by: ReviewPerson
    submitted_at: AwareDatetime
    # Who returned or approved the bindings.
    decided_by: ReviewPerson | None = None
    decided_at: AwareDatetime | None = None
    comment: Reason | None = None
    confirmed_steps: UniqueTuple[StepId] = ()

    @model_validator(mode="after")
    def _check_decision(self) -> Self:
        is_open = self.state is ReviewState.SUBMITTED
        if is_open != (self.decided_by is None) or is_open != (
            self.decided_at is None
        ):
            raise PydanticCustomError(
                "decision", "a decision needs a person and a time"
            )
        if (self.state is ReviewState.RETURNED) != (self.comment is not None):
            raise PydanticCustomError(
                "comment", "only a returned review has a comment, and needs it"
            )
        return self

    @property
    def is_self_approved(self) -> bool:
        """Tell whether one person prepared and approved the bindings."""
        return (
            self.state is ReviewState.APPROVED
            and self.decided_by is not None
            and self.decided_by.is_same(self.prepared_by)
        )


def check_comment(text: str) -> str:
    """Return the comment without the space around it.

    Raises:
        InputDataError: The comment is empty or too long, or it can have the
            number of a subscriber.
    """
    comment = text.strip()
    try:
        TypeAdapter(Reason).validate_python(comment)
    except ValidationError:
        raise InputDataError(
            "write a comment of 1 to 500 characters without 10 digits in a row"
        ) from None
    return comment


def get_binding_set_object(instance_id: str, content_rev: str) -> AuditObject:
    """Return a binding set as the audit log names it."""
    return AuditObject(
        kind=AuditObjectKind.BINDING_SET,
        object_id=f"{instance_id}@{content_rev}",
    )
