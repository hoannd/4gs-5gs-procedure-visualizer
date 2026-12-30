"""The account of the reviewer in PostgreSQL."""

from datetime import datetime

from sqlalchemy import Engine, select
from sqlalchemy.dialects.postgresql import insert

from psim_adapters.postgres.database import begin_transaction
from psim_adapters.postgres.tables import reviewer_account
from psim_core.model.review import ReviewPerson


class PostgresReviewerAdapter:
    """Adapter of ForStoringReviewer."""

    def __init__(self, engine: Engine) -> None:
        """Use an engine for a database that has all migrations."""
        self._engine = engine

    def claim(self, person: ReviewPerson, since: datetime) -> bool:
        """Keep this account when there is none yet."""
        statement = (
            insert(reviewer_account)
            .values(is_only_row=True, since=since, **person.model_dump())
            .on_conflict_do_nothing()
            .returning(reviewer_account.c.subject)
        )
        with begin_transaction(self._engine) as connection:
            return connection.execute(statement).first() is not None

    def store(self, person: ReviewPerson, since: datetime) -> None:
        """Keep this account in the place of the known one."""
        values = person.model_dump() | {"since": since}
        statement = (
            insert(reviewer_account)
            .values(is_only_row=True, **values)
            .on_conflict_do_update(index_elements=["is_only_row"], set_=values)
        )
        with begin_transaction(self._engine) as connection:
            connection.execute(statement)

    def retrieve(self) -> ReviewPerson | None:
        """Return the account, or None before the first one."""
        query = select(reviewer_account.c.subject, reviewer_account.c.name)
        with begin_transaction(self._engine) as connection:
            row = connection.execute(query).one_or_none()
        if row is None:
            return None
        return ReviewPerson(subject=row.subject, name=row.name)
