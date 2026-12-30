"""Create the table of the reviews of binding sets."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    # A pack from before this table has no row, and stays published.
    op.create_table(
        "binding_review",
        sa.Column("instance_id", sa.Text(), nullable=False),
        sa.Column("content_rev", sa.Text(), nullable=False),
        sa.Column("state", sa.Text(), nullable=False),
        sa.Column("prepared_by", postgresql.JSONB(), nullable=False),
        sa.Column(
            "submitted_at", postgresql.TIMESTAMP(timezone=True), nullable=False
        ),
        sa.Column(
            "decided_by", postgresql.JSONB(none_as_null=True), nullable=True
        ),
        sa.Column(
            "decided_at", postgresql.TIMESTAMP(timezone=True), nullable=True
        ),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("confirmed_steps", postgresql.JSONB(), nullable=False),
        sa.CheckConstraint(
            "state IN ('submitted', 'returned', 'approved')",
            name=op.f("ck_binding_review_state"),
        ),
        sa.CheckConstraint(
            "(state = 'submitted') = (decided_by IS NULL) "
            "AND (state = 'submitted') = (decided_at IS NULL)",
            name=op.f("ck_binding_review_decision"),
        ),
        sa.ForeignKeyConstraint(
            ["content_rev"],
            ["content_revision.content_rev"],
            name=op.f("fk_binding_review_content_rev"),
        ),
        sa.ForeignKeyConstraint(
            ["instance_id"],
            ["procedure_instance.instance_id"],
            name=op.f("fk_binding_review_instance_id"),
        ),
        sa.PrimaryKeyConstraint(
            "instance_id", "content_rev", name=op.f("pk_binding_review")
        ),
    )
