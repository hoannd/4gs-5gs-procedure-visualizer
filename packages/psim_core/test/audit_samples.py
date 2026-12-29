"""Events for the tests of the audit log."""

from datetime import UTC, datetime
from typing import Any

from psim_core.model.audit import AuditEntry, AuditObject, Caller
from psim_core.model.jobs import Identity
from psim_core.model.vocabulary import (
    ActorMethod,
    AuditObjectKind,
    AuditResult,
    Role,
)
from psim_core.test.catalog_samples import TRACE_ID

NOW = datetime(2026, 12, 29, 12, 0, 0, 120000, tzinfo=UTC)
ENTRY = AuditEntry(
    at=NOW,
    actor="custodian01",
    actor_role=Role.TRACE_CUSTODIAN,
    actor_method=ActorMethod.OIDC,
    action="upload_trace",
    object_kind=AuditObjectKind.TRACE,
    object_id=TRACE_ID,
    result=AuditResult.OK,
    reason="trace của phòng lab",
    origin_address="192.0.2.7",
    session_id="s-1",
    details={"files": 2, "lab": True},
)
TRACE_OBJECT = AuditObject(kind=AuditObjectKind.TRACE, object_id=TRACE_ID)


def build_entry(**changes: Any) -> AuditEntry:
    return ENTRY.model_copy(update=changes)


def build_caller(*roles: Role) -> Caller:
    return Caller(
        identity=Identity(
            subject="custodian01", roles=frozenset(roles), session_id="s-1"
        ),
        method=ActorMethod.OIDC,
        origin_address="192.0.2.7",
    )
