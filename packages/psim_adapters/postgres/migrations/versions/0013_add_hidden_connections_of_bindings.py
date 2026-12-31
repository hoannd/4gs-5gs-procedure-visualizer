"""Keep the TLS connections of a step that nobody can read."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0013"
down_revision: str | None = "0012"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    op.add_column(
        "binding",
        sa.Column(
            "hidden_connections",
            JSONB(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    # Only the rows that are there need the value. New rows bring their own.
    op.alter_column("binding", "hidden_connections", server_default=None)
