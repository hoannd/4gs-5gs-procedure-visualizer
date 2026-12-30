"""Let a published pack stay when the results of its trace go."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    op.add_column(
        "evidence_pack", sa.Column("trace_id", sa.Text(), nullable=True)
    )
    op.execute(
        "UPDATE evidence_pack SET trace_id = decode_manifest.trace_id "
        "FROM decode_manifest "
        "WHERE decode_manifest.manifest_id = evidence_pack.manifest_id"
    )
    op.alter_column("evidence_pack", "trace_id", nullable=False)
    op.create_foreign_key(
        op.f("fk_evidence_pack_trace_id"),
        "evidence_pack",
        "trace",
        ["trace_id"],
        ["trace_id"],
    )
    op.create_index(
        op.f("ix_evidence_pack_trace_id"), "evidence_pack", ["trace_id"]
    )
    for column in ("instance_id", "manifest_id"):
        op.drop_constraint(
            op.f(f"fk_evidence_pack_{column}"),
            "evidence_pack",
            type_="foreignkey",
        )
