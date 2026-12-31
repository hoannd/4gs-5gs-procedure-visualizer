"""Tables of the catalog (SAD B5-7).

A change here needs a new migration. The integration test compares the two.
"""

from collections.abc import Iterable
from typing import Any, Final

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    Double,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Integer,
    MetaData,
    Table,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, TIMESTAMP
from sqlalchemy.schema import SchemaItem

from psim_core.model.vocabulary import (
    ActorMethod,
    AnnotationOrigin,
    AuditResult,
    BindingMethod,
    BindingState,
    ClosingReason,
    DecodeQuality,
    InstanceOrigin,
    KeyKind,
    PackStatus,
    PrivacyProfile,
    ReviewState,
    ReviewStatus,
    Role,
    TraceClass,
    TraceStatus,
)

metadata: Final = MetaData(
    naming_convention={
        "pk": "pk_%(table_name)s",
        "fk": "fk_%(table_name)s_%(column_0_N_name)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ix": "ix_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
    }
)


def _text(
    name: str, *items: SchemaItem, nullable: bool = False, **options: Any
) -> Column[str]:
    return Column(name, Text, *items, nullable=nullable, **options)


def _json(name: str) -> Column[Any]:
    return Column(name, JSONB, nullable=False)


def _big(name: str) -> Column[int]:
    return Column(name, BigInteger, nullable=False)


def _time(name: str, *, nullable: bool = False) -> Column[Any]:
    return Column(name, TIMESTAMP(timezone=True), nullable=nullable)


def _one_of(name: str, values: Iterable[str]) -> CheckConstraint:
    # Not a type ENUM: a migration can change a check in one transaction.
    names = ", ".join(f"'{value}'" for value in values)
    return CheckConstraint(f"{name} IN ({names})", name=name)


trace: Final = Table(
    "trace",
    metadata,
    _text("trace_id", primary_key=True),
    _text("trace_class"),
    _text("status"),
    _json("capture_points"),
    _big("first_ts"),
    _big("last_ts"),
    _big("frame_count"),
    _text("merged_sha256"),
    _one_of("trace_class", TraceClass),
    _one_of("status", TraceStatus),
)

key_ref: Final = Table(
    "key_ref",
    metadata,
    _text("key_id", primary_key=True),
    _text("kind"),
    _json("scope"),
    _one_of("kind", KeyKind),
)

decode_manifest: Final = Table(
    "decode_manifest",
    metadata,
    _text("manifest_id", primary_key=True),
    _text("trace_id", ForeignKey("trace.trace_id"), index=True),
    _json("document"),
    _text("created_by"),
    _time("created_at"),
)

decode_manifest_key: Final = Table(
    "decode_manifest_key",
    metadata,
    _text(
        "manifest_id",
        ForeignKey("decode_manifest.manifest_id"),
        primary_key=True,
    ),
    _text("key_id", ForeignKey("key_ref.key_id"), primary_key=True, index=True),
)

correlation_run: Final = Table(
    "correlation_run",
    metadata,
    _text("correlation_rev", primary_key=True),
    _text("manifest_id", ForeignKey("decode_manifest.manifest_id")),
    _text("link_rules_rev"),
    _json("document"),
    Column("is_current", Boolean, nullable=False),
    # The target of the foreign key of detection_run.
    UniqueConstraint("correlation_rev", "manifest_id"),
)
Index(
    "uq_correlation_run_current",
    correlation_run.c.manifest_id,
    unique=True,
    postgresql_where=text("is_current"),
)

# The column manifest_id repeats the value of correlation_run. Only so can an
# index allow one current detection for each manifest (B.5.4).
detection_run: Final = Table(
    "detection_run",
    metadata,
    _text("detection_rev", primary_key=True),
    _text("correlation_rev"),
    _text("manifest_id"),
    _text("signature_rev"),
    _big("instance_count"),
    _json("document"),
    Column("is_current", Boolean, nullable=False),
    # Empty for the runs before migration 0012.
    _time("detected_at", nullable=True),
    ForeignKeyConstraint(
        ["correlation_rev", "manifest_id"],
        ["correlation_run.correlation_rev", "correlation_run.manifest_id"],
    ),
)
Index(
    "uq_detection_run_current",
    detection_run.c.manifest_id,
    unique=True,
    postgresql_where=text("is_current"),
)

ue_context: Final = Table(
    "ue_context",
    metadata,
    _text("ue_id", primary_key=True),
    _text(
        "correlation_rev",
        ForeignKey("correlation_run.correlation_rev"),
        index=True,
    ),
    _big("first_ts"),
    _big("last_ts"),
    _json("interfaces"),
    _json("merged_from"),
    _json("conflicts"),
)

ue_identifier: Final = Table(
    "ue_identifier",
    metadata,
    _text("ue_id", ForeignKey("ue_context.ue_id"), primary_key=True),
    Column("position", Integer, primary_key=True, autoincrement=False),
    _text("kind"),
    _text("value"),
    _text("scope", nullable=True),
    _big("valid_from"),
    _big("valid_to"),
    _text("evidence_key"),
    Index(None, "kind", "value"),
)

procedure_instance: Final = Table(
    "procedure_instance",
    metadata,
    _text("instance_id", primary_key=True),
    _text(
        "detection_rev", ForeignKey("detection_run.detection_rev"), index=True
    ),
    _text("ue_id", ForeignKey("ue_context.ue_id"), index=True),
    _text("family"),
    _text("signature_id"),
    _text("variant_key"),
    _json("alternatives"),
    _text("outcome"),
    Column("confidence", Double, nullable=False),
    _json("confidence_parts"),
    _big("t_start"),
    _big("t_end"),
    _json("message_keys"),
    _json("coverage"),
    _big("ciphered_count"),
    # One run stores parents and children together, in any order.
    _text(
        "parent",
        ForeignKey(
            "procedure_instance.instance_id",
            deferrable=True,
            initially="DEFERRED",
        ),
        nullable=True,
    ),
    _json("children"),
    _text("closed_by", nullable=True),
    _text("origin"),
    _one_of("closed_by", ClosingReason),
    _one_of("origin", InstanceOrigin),
)

content_revision: Final = Table(
    "content_revision",
    metadata,
    _text("content_rev", primary_key=True),
    _time("built_at"),
    _json("variants"),
)

binding: Final = Table(
    "binding",
    metadata,
    _text(
        "instance_id",
        ForeignKey("procedure_instance.instance_id"),
        primary_key=True,
    ),
    _text("step_id", primary_key=True),
    _text(
        "content_rev",
        ForeignKey("content_revision.content_rev"),
        primary_key=True,
        index=True,
    ),
    _text("state"),
    _text("decode_quality", nullable=True),
    _text("method"),
    Column("confidence", Double, nullable=False),
    _text("reason", nullable=True),
    _json("alternatives"),
    _json("hidden_connections"),
    _text("review_status"),
    _text("reviewed_by", nullable=True),
    _one_of("state", BindingState),
    _one_of("decode_quality", DecodeQuality),
    _one_of("method", BindingMethod),
    _one_of("review_status", ReviewStatus),
    CheckConstraint(
        "review_status NOT IN ('approved', 'published') "
        "OR reviewed_by IS NOT NULL",
        name="reviewer",
    ),
)

binding_message: Final = Table(
    "binding_message",
    metadata,
    _text("instance_id", primary_key=True),
    _text("step_id", primary_key=True),
    _text("content_rev", primary_key=True),
    _text("message_key", primary_key=True),
    Column("position", Integer, nullable=False),
    ForeignKeyConstraint(
        ["instance_id", "step_id", "content_rev"],
        ["binding.instance_id", "binding.step_id", "binding.content_rev"],
        ondelete="CASCADE",
    ),
)

# The review of all bindings of an instance to one build of the content.
binding_review: Final = Table(
    "binding_review",
    metadata,
    _text(
        "instance_id",
        ForeignKey("procedure_instance.instance_id"),
        primary_key=True,
    ),
    _text(
        "content_rev",
        ForeignKey("content_revision.content_rev"),
        primary_key=True,
    ),
    _text("state"),
    _json("prepared_by"),
    _time("submitted_at"),
    Column("decided_by", JSONB(none_as_null=True), nullable=True),
    _time("decided_at", nullable=True),
    _text("comment", nullable=True),
    _json("confirmed_steps"),
    _one_of("state", ReviewState),
    CheckConstraint(
        "(state = 'submitted') = (decided_by IS NULL) "
        "AND (state = 'submitted') = (decided_at IS NULL)",
        name="decision",
    ),
)

# This table has no code yet. Annotations arrive with the Studio in R1.
annotation: Final = Table(
    "annotation",
    metadata,
    Column(
        "annotation_id", BigInteger, Identity(always=True), primary_key=True
    ),
    _text(
        "instance_id",
        ForeignKey("procedure_instance.instance_id"),
        index=True,
    ),
    _text("target"),
    _text("body"),
    _text("origin"),
    _text("status"),
    _json("evidence_keys"),
    _text("author"),
    _text("accepted_by", nullable=True),
    _time("created_at"),
    _one_of("origin", AnnotationOrigin),
    _one_of("status", ReviewStatus),
)

evidence_pack: Final = Table(
    "evidence_pack",
    metadata,
    _text("pack_id", primary_key=True),
    _text("trace_id", ForeignKey("trace.trace_id"), index=True),
    # No foreign key to the instance and the manifest: a published pack stays
    # when they go with their trace (ADR-PSIM-064).
    _text("instance_id", index=True),
    _text("content_rev", ForeignKey("content_revision.content_rev")),
    _text("manifest_id"),
    Column("schema_version", Integer, nullable=False),
    _text("privacy_profile"),
    _text("status"),
    _text("supersedes", ForeignKey("evidence_pack.pack_id"), nullable=True),
    _text("prepared_by"),
    _text("approved_by"),
    _time("approved_at"),
    _one_of("privacy_profile", PrivacyProfile),
    _one_of("status", PackStatus),
)

# Table G1-6, `event_id` is its `seq`. An event has identifiers only. No
# foreign key: the log stays when a trace is deleted. Migration 0005 adds the
# trigger that refuses every change of a row.
# The lists of people behind each trace (SAD G.1.2). The IdP owns the accounts,
# so there is no table of users.
trace_person: Final = Table(
    "trace_person",
    metadata,
    _text("trace_id", ForeignKey("trace.trace_id"), primary_key=True),
    _text("subject", primary_key=True),
    _text("role", primary_key=True),
    _text("name", nullable=True),
    _time("since"),
    _one_of("role", (Role.TRACE_CUSTODIAN, Role.REVIEWER)),
)

# Only the worker can calculate the names of the files of S2 (ADR-PSIM-058).
trace_probe: Final = Table(
    "trace_probe",
    metadata,
    _text("trace_id", ForeignKey("trace.trace_id"), primary_key=True),
    _text("probe_key"),
    _text("draft_key"),
)

# The Topology Map that a person edits in the Studio (ADR-PSIM-060). A
# manifest keeps its own copy, so a change here has no effect on a result.
trace_topology: Final = Table(
    "trace_topology",
    metadata,
    _text("trace_id", ForeignKey("trace.trace_id"), primary_key=True),
    _json("document"),
    _text("saved_by"),
    _time("saved_at"),
)

# The one account with the role Reviewer (decision D-5, ADR-PSIM-065). The key
# has only one possible value, so the table has only one row.
reviewer_account: Final = Table(
    "reviewer_account",
    metadata,
    Column("is_only_row", Boolean, primary_key=True),
    _text("subject"),
    _text("name", nullable=True),
    _time("since"),
    CheckConstraint("is_only_row", name="only_row"),
)

audit_event: Final = Table(
    "audit_event",
    metadata,
    Column("event_id", BigInteger, primary_key=True, autoincrement=False),
    _time("at"),
    _text("actor"),
    _text("actor_role", nullable=True),
    _text("actor_method"),
    _text("action"),
    _text("object_kind"),
    _text("object_id"),
    _text("result"),
    _text("reason", nullable=True),
    _text("origin_address", nullable=True),
    _text("session_id", nullable=True),
    _json("details"),
    _text("prev_hash", nullable=True),
    _text("hash"),
    UniqueConstraint("hash"),
    UniqueConstraint("prev_hash", postgresql_nulls_not_distinct=True),
    _one_of("actor_method", ActorMethod),
    _one_of("result", AuditResult),
    Index(None, "object_kind", "object_id"),
)

# What the last run of a job gave (B.7.6). Procrastinate keeps the state of a
# job, but no result. No foreign key: its tables have their own migrations.
job_outcome: Final = Table(
    "job_outcome",
    metadata,
    Column("job_id", BigInteger, primary_key=True, autoincrement=False),
    _text("result", nullable=True),
    Column("next_job_id", BigInteger, nullable=True),
    _text("error_code", nullable=True),
    _text("error_detail", nullable=True),
    CheckConstraint(
        "(result IS NULL) <> (error_code IS NULL)", name="result_or_error"
    ),
    CheckConstraint(
        "(error_code IS NULL) = (error_detail IS NULL)", name="error"
    ),
)
