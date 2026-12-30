"""Create the table of the Topology Map that a person edits."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    op.create_table(
        "trace_topology",
        sa.Column("trace_id", sa.Text(), nullable=False),
        sa.Column(
            "document",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("saved_by", sa.Text(), nullable=False),
        sa.Column("saved_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["trace_id"],
            ["trace.trace_id"],
            name=op.f("fk_trace_topology_trace_id"),
        ),
        sa.PrimaryKeyConstraint("trace_id", name=op.f("pk_trace_topology")),
    )
