"""Refuse each change of the audit log, and give its events details."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Change the schema. There is no way back: restore a backup."""
    # No version before this one wrote an event, so the table is empty.
    op.add_column(
        "audit_event",
        sa.Column(
            "details", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
    )
    op.execute(
        """
        CREATE FUNCTION refuse_audit_change() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'the audit log only grows'
                USING ERRCODE = 'insufficient_privilege';
        END
        $$
        """
    )
    op.execute(
        """
        CREATE TRIGGER audit_event_append_only
        BEFORE UPDATE OR DELETE OR TRUNCATE ON audit_event
        FOR EACH STATEMENT EXECUTE FUNCTION refuse_audit_change()
        """
    )
    # A session can turn off the usual triggers with one setting.
    op.execute(
        "ALTER TABLE audit_event ENABLE ALWAYS TRIGGER audit_event_append_only"
    )
