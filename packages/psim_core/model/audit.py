"""Events of the audit log and the chain of their hashes (SAD G.1.4)."""

import hashlib
import re
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Annotated, Final, NamedTuple, Self

from pydantic import (
    AfterValidator,
    AwareDatetime,
    Field,
    JsonValue,
    StrictBool,
    StrictInt,
    StrictStr,
    TypeAdapter,
)
from pydantic_core import PydanticCustomError, ValidationError

from psim_core.model.contract import Contract
from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import SHA256Hex, encode_canonical_json
from psim_core.model.jobs import Identity, Requester
from psim_core.model.vocabulary import (
    ActorMethod,
    AuditObjectKind,
    AuditResult,
    Role,
)

_HASH_TAG: Final = b"psim-audit-v1\n"
# An IMSI has up to 15 digits, and an MSISDN has 10 or more in most countries.
_LONG_NUMBER: Final = re.compile(r"\d{10}")

type AuditContent = Mapping[str, JsonValue]


def _refuse_long_number(value: str) -> str:
    # Nobody can delete an event, so an IMSI in a reason would stay forever.
    if _LONG_NUMBER.search(value):
        raise PydanticCustomError(
            "long_number", "a reason may not have 10 digits in a row"
        )
    return value


ActionName = Annotated[str, Field(pattern=r"^[a-z][a-z_]{0,63}$")]
Reason = Annotated[
    str,
    Field(min_length=1, max_length=500),
    AfterValidator(_refuse_long_number),
]


def check_reason(text: str, name: str = "reason") -> str:
    """Return a reason without the space around it.

    Args:
        text: What the person wrote.
        name: What the person knows it as.

    Raises:
        InputDataError: The text is empty or too long, or it can have the
            number of a subscriber. The error does not repeat the text.
    """
    reason = text.strip()
    try:
        TypeAdapter(Reason).validate_python(reason)
    except ValidationError:
        raise InputDataError(
            f"write a {name} of 1 to 500 characters without 10 digits in a row"
        ) from None
    return reason


class Caller(Contract):
    """Who calls a use case, and from where."""

    identity: Identity
    method: ActorMethod
    origin_address: str | None = None

    @classmethod
    def from_requester(
        cls, requester: Requester, *, raw_permission: bool = False
    ) -> Self:
        """Return the person behind a job, in the role that allowed it.

        Args:
            requester: The person, as the policy answered before the job.
            raw_permission: The policy also allowed a pack with real values.
        """
        return cls(
            identity=Identity(
                subject=requester.subject,
                name=requester.name,
                roles=frozenset({requester.role} if requester.role else ()),
                raw_permission=raw_permission,
                session_id=requester.session_id,
            ),
            method=requester.method,
            origin_address=requester.origin_address,
        )


class AuditObject(Contract):
    """What an operation works on. The ID is a code, never a value."""

    kind: AuditObjectKind
    object_id: str = Field(min_length=1, max_length=200)


class AuditEntry(Contract):
    """What one event says (table G1-6), before it is in the log."""

    at: AwareDatetime
    actor: str = Field(min_length=1)
    actor_role: Role | None = None
    actor_method: ActorMethod
    action: ActionName
    object_kind: AuditObjectKind
    object_id: str = Field(min_length=1)
    result: AuditResult
    reason: Reason | None = None
    origin_address: str | None = None
    session_id: str | None = None
    # Facts of one kind of event, such as `self_approved`. Codes only.
    details: Mapping[str, StrictStr | StrictInt | StrictBool] = Field(
        default_factory=dict
    )

    def build_content(self) -> AuditContent:
        """Return the fields that go into the hash.

        An empty field is absent. So a later version can add a field, and the
        hashes of the older events stay correct.
        """
        content = self.model_dump(mode="json", exclude_none=True)
        content["at"] = format_audit_time(self.at)
        return content


def format_audit_time(value: datetime) -> str:
    """Return a time in UTC with microseconds, as it goes into the hash."""
    moment = value.astimezone(UTC).replace(tzinfo=None)
    return f"{moment.isoformat(timespec='microseconds')}Z"


class AuditQuery(Contract):
    """Which events a reader wants. An empty field allows all values."""

    actor: str | None = None
    action: str | None = None
    object_kind: AuditObjectKind | None = None
    object_id: str | None = None
    result: AuditResult | None = None
    # Only events with a smaller number, to read the next page.
    before: int | None = Field(default=None, ge=1)
    limit: int = Field(default=100, ge=1, le=500)


class AuditAnchor(Contract):
    """The end of the log at one time. A copy outside PSIM protects it."""

    seq: int = Field(ge=1)
    hash: SHA256Hex


class AuditEvent(NamedTuple):
    """One event as the log holds it.

    The content has no exact types: the check of the log must also read an
    event that somebody changed.
    """

    seq: int
    content: AuditContent
    prev_hash: str | None
    hash: str

    @classmethod
    def seal(cls, entry: AuditEntry, last: AuditAnchor | None) -> Self:
        """Make the event that follows the last one."""
        seq = 1 if last is None else last.seq + 1
        prev_hash = None if last is None else last.hash
        content = entry.build_content()
        return cls(
            seq=seq,
            content=content,
            prev_hash=prev_hash,
            hash=_compute_hash(seq, content, prev_hash),
        )

    def compute_hash(self) -> str:
        """Return the hash that the event must have.

        Raises:
            CanonicalJSONError: Somebody stored a value that has no hash.
        """
        return _compute_hash(self.seq, self.content, self.prev_hash)


def _compute_hash(
    seq: int, content: AuditContent, prev_hash: str | None
) -> str:
    document: JsonValue = {**content, "seq": seq, "prev_hash": prev_hash}
    data = _HASH_TAG + encode_canonical_json(document)
    return hashlib.sha256(data).hexdigest()
