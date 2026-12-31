"""Add the time of a detection."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0012"
down_revision: str | None = "0011"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    # The older runs stay without a time, because nothing kept it.
    op.add_column(
        "detection_run",
        sa.Column(
            "detected_at", postgresql.TIMESTAMP(timezone=True), nullable=True
        ),
    )
