"""Create the table with the results and the errors of the jobs."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    op.create_table(
        "job_outcome",
        sa.Column(
            "job_id", sa.BigInteger(), autoincrement=False, nullable=False
        ),
        sa.Column("result", sa.Text(), nullable=True),
        sa.Column("next_job_id", sa.BigInteger(), nullable=True),
        sa.Column("error_code", sa.Text(), nullable=True),
        sa.Column("error_detail", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "(result IS NULL) <> (error_code IS NULL)",
            name=op.f("ck_job_outcome_result_or_error"),
        ),
        sa.CheckConstraint(
            "(error_code IS NULL) = (error_detail IS NULL)",
            name=op.f("ck_job_outcome_error"),
        ),
        sa.PrimaryKeyConstraint("job_id", name=op.f("pk_job_outcome")),
    )
