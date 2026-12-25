"""Create the tables of the catalog (SAD B5-7)."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | None = None
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    op.create_table(
        "audit_event",
        sa.Column(
            "event_id", sa.BigInteger(), autoincrement=False, nullable=False
        ),
        sa.Column("at", postgresql.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("actor", sa.Text(), nullable=False),
        sa.Column("actor_role", sa.Text(), nullable=True),
        sa.Column("actor_method", sa.Text(), nullable=False),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("object_kind", sa.Text(), nullable=False),
        sa.Column("object_id", sa.Text(), nullable=False),
        sa.Column("result", sa.Text(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("origin_address", sa.Text(), nullable=True),
        sa.Column("session_id", sa.Text(), nullable=True),
        sa.Column("prev_hash", sa.Text(), nullable=True),
        sa.Column("hash", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "actor_method IN ('oidc', 'mcp_token', 'cli', 'service')",
            name=op.f("ck_audit_event_actor_method"),
        ),
        sa.CheckConstraint(
            "result IN ('ok', 'denied', 'error')",
            name=op.f("ck_audit_event_result"),
        ),
        sa.PrimaryKeyConstraint("event_id", name=op.f("pk_audit_event")),
        sa.UniqueConstraint("hash", name=op.f("uq_audit_event_hash")),
        sa.UniqueConstraint(
            "prev_hash",
            name=op.f("uq_audit_event_prev_hash"),
            postgresql_nulls_not_distinct=True,
        ),
    )
    op.create_index(
        op.f("ix_audit_event_object_kind_object_id"),
        "audit_event",
        ["object_kind", "object_id"],
        unique=False,
    )
    op.create_table(
        "content_revision",
        sa.Column("content_rev", sa.Text(), nullable=False),
        sa.Column(
            "built_at", postgresql.TIMESTAMP(timezone=True), nullable=False
        ),
        sa.Column(
            "variants", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.PrimaryKeyConstraint(
            "content_rev", name=op.f("pk_content_revision")
        ),
    )
    op.create_table(
        "key_ref",
        sa.Column("key_id", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column(
            "scope", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.CheckConstraint(
            "kind IN ('sim', 'kasme', 'kamf', 'knas', 'tls_keylog', 'ikev2', 'esp')",
            name=op.f("ck_key_ref_kind"),
        ),
        sa.PrimaryKeyConstraint("key_id", name=op.f("pk_key_ref")),
    )
    op.create_table(
        "trace",
        sa.Column("trace_id", sa.Text(), nullable=False),
        sa.Column("trace_class", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column(
            "capture_points",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("first_ts", sa.BigInteger(), nullable=False),
        sa.Column("last_ts", sa.BigInteger(), nullable=False),
        sa.Column("frame_count", sa.BigInteger(), nullable=False),
        sa.Column("merged_sha256", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "status IN ('uploaded', 'ingested', 'decoded', 'archived', 'purged')",
            name=op.f("ck_trace_status"),
        ),
        sa.CheckConstraint(
            "trace_class IN ('real', 'lab')", name=op.f("ck_trace_trace_class")
        ),
        sa.PrimaryKeyConstraint("trace_id", name=op.f("pk_trace")),
    )
    op.create_table(
        "decode_manifest",
        sa.Column("manifest_id", sa.Text(), nullable=False),
        sa.Column("trace_id", sa.Text(), nullable=False),
        sa.Column(
            "document", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("created_by", sa.Text(), nullable=False),
        sa.Column(
            "created_at", postgresql.TIMESTAMP(timezone=True), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["trace_id"],
            ["trace.trace_id"],
            name=op.f("fk_decode_manifest_trace_id"),
        ),
        sa.PrimaryKeyConstraint("manifest_id", name=op.f("pk_decode_manifest")),
    )
    op.create_index(
        op.f("ix_decode_manifest_trace_id"),
        "decode_manifest",
        ["trace_id"],
        unique=False,
    )
    op.create_table(
        "correlation_run",
        sa.Column("correlation_rev", sa.Text(), nullable=False),
        sa.Column("manifest_id", sa.Text(), nullable=False),
        sa.Column("link_rules_rev", sa.Text(), nullable=False),
        sa.Column(
            "document", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("is_current", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["manifest_id"],
            ["decode_manifest.manifest_id"],
            name=op.f("fk_correlation_run_manifest_id"),
        ),
        sa.PrimaryKeyConstraint(
            "correlation_rev", name=op.f("pk_correlation_run")
        ),
        sa.UniqueConstraint(
            "correlation_rev",
            "manifest_id",
            name=op.f("uq_correlation_run_correlation_rev_manifest_id"),
        ),
    )
    op.create_index(
        "uq_correlation_run_current",
        "correlation_run",
        ["manifest_id"],
        unique=True,
        postgresql_where=sa.text("is_current"),
    )
    op.create_table(
        "decode_manifest_key",
        sa.Column("manifest_id", sa.Text(), nullable=False),
        sa.Column("key_id", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["key_id"],
            ["key_ref.key_id"],
            name=op.f("fk_decode_manifest_key_key_id"),
        ),
        sa.ForeignKeyConstraint(
            ["manifest_id"],
            ["decode_manifest.manifest_id"],
            name=op.f("fk_decode_manifest_key_manifest_id"),
        ),
        sa.PrimaryKeyConstraint(
            "manifest_id", "key_id", name=op.f("pk_decode_manifest_key")
        ),
    )
    op.create_index(
        op.f("ix_decode_manifest_key_key_id"),
        "decode_manifest_key",
        ["key_id"],
        unique=False,
    )
    op.create_table(
        "detection_run",
        sa.Column("detection_rev", sa.Text(), nullable=False),
        sa.Column("correlation_rev", sa.Text(), nullable=False),
        sa.Column("manifest_id", sa.Text(), nullable=False),
        sa.Column("signature_rev", sa.Text(), nullable=False),
        sa.Column("instance_count", sa.BigInteger(), nullable=False),
        sa.Column(
            "document", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("is_current", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["correlation_rev", "manifest_id"],
            ["correlation_run.correlation_rev", "correlation_run.manifest_id"],
            name=op.f("fk_detection_run_correlation_rev_manifest_id"),
        ),
        sa.PrimaryKeyConstraint("detection_rev", name=op.f("pk_detection_run")),
    )
    op.create_index(
        "uq_detection_run_current",
        "detection_run",
        ["manifest_id"],
        unique=True,
        postgresql_where=sa.text("is_current"),
    )
    op.create_table(
        "ue_context",
        sa.Column("ue_id", sa.Text(), nullable=False),
        sa.Column("correlation_rev", sa.Text(), nullable=False),
        sa.Column("first_ts", sa.BigInteger(), nullable=False),
        sa.Column("last_ts", sa.BigInteger(), nullable=False),
        sa.Column(
            "interfaces",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column(
            "merged_from",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column(
            "conflicts", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["correlation_rev"],
            ["correlation_run.correlation_rev"],
            name=op.f("fk_ue_context_correlation_rev"),
        ),
        sa.PrimaryKeyConstraint("ue_id", name=op.f("pk_ue_context")),
    )
    op.create_index(
        op.f("ix_ue_context_correlation_rev"),
        "ue_context",
        ["correlation_rev"],
        unique=False,
    )
    op.create_table(
        "procedure_instance",
        sa.Column("instance_id", sa.Text(), nullable=False),
        sa.Column("detection_rev", sa.Text(), nullable=False),
        sa.Column("ue_id", sa.Text(), nullable=False),
        sa.Column("family", sa.Text(), nullable=False),
        sa.Column("signature_id", sa.Text(), nullable=False),
        sa.Column("variant_key", sa.Text(), nullable=False),
        sa.Column(
            "alternatives",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("outcome", sa.Text(), nullable=False),
        sa.Column("confidence", sa.Double(), nullable=False),
        sa.Column(
            "confidence_parts",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("t_start", sa.BigInteger(), nullable=False),
        sa.Column("t_end", sa.BigInteger(), nullable=False),
        sa.Column(
            "message_keys",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column(
            "coverage", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("ciphered_count", sa.BigInteger(), nullable=False),
        sa.Column("parent", sa.Text(), nullable=True),
        sa.Column(
            "children", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("closed_by", sa.Text(), nullable=True),
        sa.Column("origin", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "closed_by IN ('end', 'failure', 'window', 'trace_end', 'new_start')",
            name=op.f("ck_procedure_instance_closed_by"),
        ),
        sa.CheckConstraint(
            "origin IN ('detected', 'manual')",
            name=op.f("ck_procedure_instance_origin"),
        ),
        sa.ForeignKeyConstraint(
            ["detection_rev"],
            ["detection_run.detection_rev"],
            name=op.f("fk_procedure_instance_detection_rev"),
        ),
        sa.ForeignKeyConstraint(
            ["parent"],
            ["procedure_instance.instance_id"],
            name=op.f("fk_procedure_instance_parent"),
            initially="DEFERRED",
            deferrable=True,
        ),
        sa.ForeignKeyConstraint(
            ["ue_id"],
            ["ue_context.ue_id"],
            name=op.f("fk_procedure_instance_ue_id"),
        ),
        sa.PrimaryKeyConstraint(
            "instance_id", name=op.f("pk_procedure_instance")
        ),
    )
    op.create_index(
        op.f("ix_procedure_instance_detection_rev"),
        "procedure_instance",
        ["detection_rev"],
        unique=False,
    )
    op.create_index(
        op.f("ix_procedure_instance_ue_id"),
        "procedure_instance",
        ["ue_id"],
        unique=False,
    )
    op.create_table(
        "ue_identifier",
        sa.Column("ue_id", sa.Text(), nullable=False),
        sa.Column(
            "position", sa.Integer(), autoincrement=False, nullable=False
        ),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("scope", sa.Text(), nullable=True),
        sa.Column("valid_from", sa.BigInteger(), nullable=False),
        sa.Column("valid_to", sa.BigInteger(), nullable=False),
        sa.Column("evidence_key", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["ue_id"], ["ue_context.ue_id"], name=op.f("fk_ue_identifier_ue_id")
        ),
        sa.PrimaryKeyConstraint(
            "ue_id", "position", name=op.f("pk_ue_identifier")
        ),
    )
    op.create_index(
        op.f("ix_ue_identifier_kind_value"),
        "ue_identifier",
        ["kind", "value"],
        unique=False,
    )
    op.create_table(
        "annotation",
        sa.Column(
            "annotation_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            nullable=False,
        ),
        sa.Column("instance_id", sa.Text(), nullable=False),
        sa.Column("target", sa.Text(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("origin", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column(
            "evidence_keys",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("author", sa.Text(), nullable=False),
        sa.Column("accepted_by", sa.Text(), nullable=True),
        sa.Column(
            "created_at", postgresql.TIMESTAMP(timezone=True), nullable=False
        ),
        sa.CheckConstraint(
            "origin IN ('human', 'ai_draft')", name=op.f("ck_annotation_origin")
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'approved', 'published', 'superseded')",
            name=op.f("ck_annotation_status"),
        ),
        sa.ForeignKeyConstraint(
            ["instance_id"],
            ["procedure_instance.instance_id"],
            name=op.f("fk_annotation_instance_id"),
        ),
        sa.PrimaryKeyConstraint("annotation_id", name=op.f("pk_annotation")),
    )
    op.create_index(
        op.f("ix_annotation_instance_id"),
        "annotation",
        ["instance_id"],
        unique=False,
    )
    op.create_table(
        "binding",
        sa.Column("instance_id", sa.Text(), nullable=False),
        sa.Column("step_id", sa.Text(), nullable=False),
        sa.Column("content_rev", sa.Text(), nullable=False),
        sa.Column("state", sa.Text(), nullable=False),
        sa.Column("decode_quality", sa.Text(), nullable=True),
        sa.Column("method", sa.Text(), nullable=False),
        sa.Column("confidence", sa.Double(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("review_status", sa.Text(), nullable=False),
        sa.Column("reviewed_by", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "decode_quality IN ('full', 'partial')",
            name=op.f("ck_binding_decode_quality"),
        ),
        sa.CheckConstraint(
            "method IN ('anchor', 'typed', 'typed_first', 'typed_weak', 'positional', 'window', 'manual', 'none')",
            name=op.f("ck_binding_method"),
        ),
        sa.CheckConstraint(
            "review_status IN ('draft', 'approved', 'published', 'superseded')",
            name=op.f("ck_binding_review_status"),
        ),
        sa.CheckConstraint(
            "review_status NOT IN ('approved', 'published') OR reviewed_by IS NOT NULL",
            name=op.f("ck_binding_reviewer"),
        ),
        sa.CheckConstraint(
            "state IN ('BOUND', 'BOUND_MULTI', 'CIPHERED', 'NO_PACKET')",
            name=op.f("ck_binding_state"),
        ),
        sa.ForeignKeyConstraint(
            ["content_rev"],
            ["content_revision.content_rev"],
            name=op.f("fk_binding_content_rev"),
        ),
        sa.ForeignKeyConstraint(
            ["instance_id"],
            ["procedure_instance.instance_id"],
            name=op.f("fk_binding_instance_id"),
        ),
        sa.PrimaryKeyConstraint(
            "instance_id", "step_id", "content_rev", name=op.f("pk_binding")
        ),
    )
    op.create_index(
        op.f("ix_binding_content_rev"), "binding", ["content_rev"], unique=False
    )
    op.create_table(
        "evidence_pack",
        sa.Column("pack_id", sa.Text(), nullable=False),
        sa.Column("instance_id", sa.Text(), nullable=False),
        sa.Column("content_rev", sa.Text(), nullable=False),
        sa.Column("manifest_id", sa.Text(), nullable=False),
        sa.Column("schema_version", sa.Integer(), nullable=False),
        sa.Column("privacy_profile", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("supersedes", sa.Text(), nullable=True),
        sa.Column("prepared_by", sa.Text(), nullable=False),
        sa.Column("approved_by", sa.Text(), nullable=False),
        sa.Column(
            "approved_at", postgresql.TIMESTAMP(timezone=True), nullable=False
        ),
        sa.CheckConstraint(
            "privacy_profile IN ('raw', 'pseudonymized')",
            name=op.f("ck_evidence_pack_privacy_profile"),
        ),
        sa.CheckConstraint(
            "status IN ('approved', 'published', 'superseded', 'withdrawn')",
            name=op.f("ck_evidence_pack_status"),
        ),
        sa.ForeignKeyConstraint(
            ["content_rev"],
            ["content_revision.content_rev"],
            name=op.f("fk_evidence_pack_content_rev"),
        ),
        sa.ForeignKeyConstraint(
            ["instance_id"],
            ["procedure_instance.instance_id"],
            name=op.f("fk_evidence_pack_instance_id"),
        ),
        sa.ForeignKeyConstraint(
            ["manifest_id"],
            ["decode_manifest.manifest_id"],
            name=op.f("fk_evidence_pack_manifest_id"),
        ),
        sa.ForeignKeyConstraint(
            ["supersedes"],
            ["evidence_pack.pack_id"],
            name=op.f("fk_evidence_pack_supersedes"),
        ),
        sa.PrimaryKeyConstraint("pack_id", name=op.f("pk_evidence_pack")),
    )
    op.create_index(
        op.f("ix_evidence_pack_instance_id"),
        "evidence_pack",
        ["instance_id"],
        unique=False,
    )
    op.create_table(
        "binding_message",
        sa.Column("instance_id", sa.Text(), nullable=False),
        sa.Column("step_id", sa.Text(), nullable=False),
        sa.Column("content_rev", sa.Text(), nullable=False),
        sa.Column("message_key", sa.Text(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["instance_id", "step_id", "content_rev"],
            ["binding.instance_id", "binding.step_id", "binding.content_rev"],
            name=op.f("fk_binding_message_instance_id_step_id_content_rev"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "instance_id",
            "step_id",
            "content_rev",
            "message_key",
            name=op.f("pk_binding_message"),
        ),
    )
