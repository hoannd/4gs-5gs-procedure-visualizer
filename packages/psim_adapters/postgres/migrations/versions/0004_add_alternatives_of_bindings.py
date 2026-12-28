"""Keep the other messages that a step could have (SAD C.8.2)."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    op.add_column(
        "binding",
        sa.Column(
            "alternatives",
            JSONB(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    # Only the rows that are there need the value. New rows bring their own.
    op.alter_column("binding", "alternatives", server_default=None)
