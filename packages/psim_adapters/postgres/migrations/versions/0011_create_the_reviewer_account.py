"""Create the table with the one account of the reviewer."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    # It starts empty: the next reviewer who decides something gets the place.
    op.create_table(
        "reviewer_account",
        sa.Column("is_only_row", sa.Boolean(), nullable=False),
        sa.Column("subject", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=True),
        sa.Column("since", postgresql.TIMESTAMP(timezone=True), nullable=False),
        sa.CheckConstraint(
            "is_only_row", name=op.f("ck_reviewer_account_only_row")
        ),
        sa.PrimaryKeyConstraint(
            "is_only_row", name=op.f("pk_reviewer_account")
        ),
    )
