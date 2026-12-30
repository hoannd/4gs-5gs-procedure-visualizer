"""Create the table with the people of each trace."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    # An older trace has no login behind it, so nobody goes on its list.
    op.create_table(
        "trace_person",
        sa.Column("trace_id", sa.Text(), nullable=False),
        sa.Column("subject", sa.Text(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=True),
        sa.Column("since", postgresql.TIMESTAMP(timezone=True), nullable=False),
        sa.CheckConstraint(
            "role IN ('trace_custodian', 'reviewer')",
            name=op.f("ck_trace_person_role"),
        ),
        sa.ForeignKeyConstraint(
            ["trace_id"],
            ["trace.trace_id"],
            name=op.f("fk_trace_person_trace_id"),
        ),
        sa.PrimaryKeyConstraint(
            "trace_id", "subject", "role", name=op.f("pk_trace_person")
        ),
    )
