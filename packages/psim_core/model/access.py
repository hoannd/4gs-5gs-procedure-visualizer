"""The policy: who may do what on which trace (SAD G.1.2, ADR-PSIM-017).

Each use case asks `authorize`, so the API and the command line follow the
same rules. It is in the model because no context may import another one.
"""

from collections.abc import Mapping, Sequence
from enum import Enum, StrEnum, auto
from typing import Final, Self

from pydantic import AwareDatetime, Field

from psim_core.model.catalog import Trace
from psim_core.model.contract import Contract
from psim_core.model.errors import AccessDeniedError, HiddenTraceError
from psim_core.model.identifiers import TraceId
from psim_core.model.jobs import Identity
from psim_core.model.vocabulary import Role, TraceClass


class Action(StrEnum):
    """What a person can do in R1. Later releases add their rows."""

    VIEW_PUBLISHED_PACK = "view_published_pack"
    VIEW_RAW_PACK = "view_raw_pack"
    EDIT_CONTENT = "edit_content"
    UPLOAD_TRACE = "upload_trace"
    VIEW_TRACE = "view_trace"
    LIST_TRACES = "list_traces"
    RUN_PIPELINE = "run_pipeline"
    DOWNLOAD_TRACE = "download_trace"
    PURGE_TRACE = "purge_trace"
    MANAGE_KEYS = "manage_keys"
    EDIT_BINDINGS = "edit_bindings"
    SUBMIT_REVIEW = "submit_review"
    RETURN_REVIEW = "return_review"
    APPROVE_PACK = "approve_pack"
    PUBLISH_PACK = "publish_pack"
    WITHDRAW_PACK = "withdraw_pack"
    SET_DEFAULT_PACK = "set_default_pack"
    EXPORT_PACKS = "export_packs"
    ACTIVATE_CONTENT = "activate_content"
    PROPOSE_RAW_PROFILE = "propose_raw_profile"
    CHOOSE_RAW_PROFILE = "choose_raw_profile"
    READ_AUDIT_LOG = "read_audit_log"
    CHANGE_REVIEWER = "change_reviewer"
    BACK_UP_DATA = "back_up_data"
    RESTORE_DATA = "restore_data"


class TracePerson(Contract):
    """A person on the list of a trace, and the role on this list."""

    subject: str = Field(min_length=1)
    name: str | None = None
    role: Role
    since: AwareDatetime


class TraceAccess(Contract):
    """The people of one trace. The values are subjects of identities."""

    trace_id: TraceId
    trace_class: TraceClass
    custodians: frozenset[str] = frozenset()
    reviewers: frozenset[str] = frozenset()

    @classmethod
    def build(cls, trace: Trace, people: Sequence[TracePerson]) -> Self:
        """Return the lists of a trace from its entries in the catalog."""

        def select(role: Role) -> frozenset[str]:
            return frozenset(
                person.subject for person in people if person.role is role
            )

        return cls(
            trace_id=trace.trace_id,
            trace_class=trace.trace_class,
            custodians=select(Role.TRACE_CUSTODIAN),
            reviewers=select(Role.REVIEWER),
        )


class _Rule(Enum):
    """What a role needs besides the role itself."""

    ALWAYS = auto()
    # A lab trace, or a real trace that lists the person in this role.
    VISIBLE = auto()
    # The trace lists the person in this role, also when it is a lab trace.
    LISTED = auto()
    # As VISIBLE, and the person has the separate permission `raw`.
    RAW = auto()


_VISIBLE_TO_BOTH: Final = {
    Role.TRACE_CUSTODIAN: _Rule.VISIBLE,
    Role.REVIEWER: _Rule.VISIBLE,
}

# Table G1-4. A role that is absent may not do the action.
_POLICY: Final[Mapping[Action, Mapping[Role, _Rule]]] = {
    Action.VIEW_PUBLISHED_PACK: dict.fromkeys(Role, _Rule.ALWAYS),
    Action.VIEW_RAW_PACK: {
        Role.TRACE_CUSTODIAN: _Rule.LISTED,
        Role.REVIEWER: _Rule.RAW,
    },
    Action.EDIT_CONTENT: {Role.CONTENT_AUTHOR: _Rule.ALWAYS},
    Action.UPLOAD_TRACE: {Role.TRACE_CUSTODIAN: _Rule.ALWAYS},
    Action.VIEW_TRACE: _VISIBLE_TO_BOTH,
    # The list has only the traces for which VIEW_TRACE is allowed.
    Action.LIST_TRACES: {
        Role.TRACE_CUSTODIAN: _Rule.ALWAYS,
        Role.REVIEWER: _Rule.ALWAYS,
    },
    Action.RUN_PIPELINE: {Role.TRACE_CUSTODIAN: _Rule.VISIBLE},
    Action.DOWNLOAD_TRACE: {Role.TRACE_CUSTODIAN: _Rule.LISTED},
    # Only who sent the trace, or an Admin on request (C.1.5).
    Action.PURGE_TRACE: {
        Role.TRACE_CUSTODIAN: _Rule.LISTED,
        Role.ADMIN: _Rule.ALWAYS,
    },
    Action.MANAGE_KEYS: {Role.TRACE_CUSTODIAN: _Rule.LISTED},
    Action.EDIT_BINDINGS: _VISIBLE_TO_BOTH,
    # Not in the table. Figure C8-2 and table B7-3 give it to the custodian.
    Action.SUBMIT_REVIEW: {Role.TRACE_CUSTODIAN: _Rule.VISIBLE},
    Action.RETURN_REVIEW: {Role.REVIEWER: _Rule.VISIBLE},
    Action.APPROVE_PACK: {Role.REVIEWER: _Rule.VISIBLE},
    Action.PUBLISH_PACK: {Role.REVIEWER: _Rule.VISIBLE},
    # Each viewer sees a published pack, so it is no secret, and its trace can
    # be gone. A pack with a fault must not wait for the list of the trace.
    Action.WITHDRAW_PACK: {Role.REVIEWER: _Rule.ALWAYS},
    Action.SET_DEFAULT_PACK: {Role.REVIEWER: _Rule.ALWAYS},
    # The copy leaves the server, and nobody can take it back.
    Action.EXPORT_PACKS: {Role.REVIEWER: _Rule.ALWAYS},
    # A step of the installation, without data of a trace.
    Action.ACTIVATE_CONTENT: {Role.ADMIN: _Rule.ALWAYS},
    Action.PROPOSE_RAW_PROFILE: {Role.TRACE_CUSTODIAN: _Rule.VISIBLE},
    Action.CHOOSE_RAW_PROFILE: {Role.REVIEWER: _Rule.RAW},
    Action.READ_AUDIT_LOG: {Role.ADMIN: _Rule.ALWAYS},
    Action.CHANGE_REVIEWER: {Role.ADMIN: _Rule.ALWAYS},
    # Not in the table. A copy of all traces is the work of the operator, who
    # does not get the right to read one in PSIM (ADR-PSIM-068).
    Action.BACK_UP_DATA: {Role.ADMIN: _Rule.ALWAYS},
    Action.RESTORE_DATA: {Role.ADMIN: _Rule.ALWAYS},
}


def authorize(
    identity: Identity, action: Action, trace: TraceAccess | None = None
) -> Role:
    """Return the role that allows the action, for the audit log.

    If two roles allow it, the first one in the order of `Role` counts.

    Raises:
        HiddenTraceError: The person may not know that the trace exists.
        AccessDeniedError: No role of the person allows the action.
        ValueError: The action needs a trace, and the caller gave none.
    """
    rules = _POLICY[action]
    if trace is None and any(
        rule is not _Rule.ALWAYS for rule in rules.values()
    ):
        raise ValueError(f"{action} needs the trace")
    for role in Role:
        if (
            role in identity.roles
            and role in rules
            and _is_met(rules[role], role, identity, trace)
        ):
            return role
    if trace is not None and not _can_see(identity, trace):
        # The same words as for a trace that the catalog does not have.
        raise HiddenTraceError(f"the catalog has no trace {trace.trace_id}")
    raise AccessDeniedError(f"no role of this user allows {action}")


def _is_met(
    rule: _Rule, role: Role, identity: Identity, trace: TraceAccess | None
) -> bool:
    if rule is _Rule.ALWAYS:
        return True
    if trace is None:
        return False
    match rule:
        case _Rule.VISIBLE:
            return _is_visible(role, identity, trace)
        case _Rule.LISTED:
            return _is_listed(role, identity, trace)
        case _Rule.RAW:
            return identity.raw_permission and _is_visible(
                role, identity, trace
            )


def _is_listed(role: Role, identity: Identity, trace: TraceAccess) -> bool:
    people = {
        Role.TRACE_CUSTODIAN: trace.custodians,
        Role.REVIEWER: trace.reviewers,
    }
    return identity.subject in people.get(role, frozenset())


def _is_visible(role: Role, identity: Identity, trace: TraceAccess) -> bool:
    return trace.trace_class is TraceClass.LAB or _is_listed(
        role, identity, trace
    )


def _can_see(identity: Identity, trace: TraceAccess) -> bool:
    # The existence of a lab trace is no secret, so its refusal is plain.
    return trace.trace_class is TraceClass.LAB or any(
        _is_listed(role, identity, trace) for role in identity.roles
    )
