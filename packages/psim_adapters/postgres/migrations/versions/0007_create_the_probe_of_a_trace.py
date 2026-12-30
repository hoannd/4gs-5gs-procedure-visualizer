"""Create the table that names the last files of S2 for each trace."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    # An older trace has no row until S2 runs again.
    op.create_table(
        "trace_probe",
        sa.Column("trace_id", sa.Text(), nullable=False),
        sa.Column("probe_key", sa.Text(), nullable=False),
        sa.Column("draft_key", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["trace_id"],
            ["trace.trace_id"],
            name=op.f("fk_trace_probe_trace_id"),
        ),
        sa.PrimaryKeyConstraint("trace_id", name=op.f("pk_trace_probe")),
    )
