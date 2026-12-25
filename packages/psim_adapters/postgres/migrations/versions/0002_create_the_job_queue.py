"""Create the tables and functions of Procrastinate 3.12.0.

A newer version of the package needs its own migration here, made from the
files in `procrastinate/sql/migrations`.
"""

from collections.abc import Sequence
from pathlib import Path

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None

_SCHEMA = Path(__file__).parents[1] / "procrastinate_3_12_0.sql"


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    # The driver reads `%` as the start of a parameter, so it is doubled.
    schema = _SCHEMA.read_text(encoding="utf-8").replace("%", "%%")
    op.get_bind().exec_driver_sql(schema)
