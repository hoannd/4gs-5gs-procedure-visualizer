"""Connect to the database and bring its schema up to date."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Final

from alembic import command
from alembic.config import Config
from sqlalchemy import Connection, Engine, create_engine, make_url
from sqlalchemy.exc import DBAPIError

from psim_core.model.errors import ConflictError, TemporaryError

_ALEMBIC_INI: Final = Path(__file__).with_name("alembic.ini")
# Procrastinate has its own tables. Their SQL is in a migration of its own.
_QUEUE_PREFIX: Final = "procrastinate_"
# Classes of SQLSTATE that a new try can solve: connection, transaction
# rollback, resources and operator intervention.
_TEMPORARY_CLASSES: Final = frozenset({"08", "40", "53", "57"})


def build_engine(url: str) -> Engine:
    """Make an engine from a URL such as `postgresql://user@host/name`.

    The engine never shows parameters in an error or in the log, because
    they can hold subscriber data.
    """
    return create_engine(
        make_url(url).set(drivername="postgresql+psycopg"),
        hide_parameters=True,
        pool_pre_ping=True,
    )


@contextmanager
def begin_transaction(engine: Engine) -> Iterator[Connection]:
    """Run the block in one transaction, with the errors of PSIM.

    Raises:
        TemporaryError: The database does not answer.
        ConflictError: The database refused the data.
    """
    try:
        with engine.begin() as connection:
            yield connection
    except DBAPIError as err:
        state = getattr(err.orig, "sqlstate", None)
        # No state means that no server answered.
        if state is None or state[:2] in _TEMPORARY_CLASSES:
            raise TemporaryError("the database does not answer") from None
        # The text of the driver can hold subscriber data.
        raise ConflictError(
            f"the database refused the data, SQLSTATE {state}"
        ) from None


def migrate_database(url: str) -> None:
    """Run all migrations that the database does not have yet."""
    command.upgrade(build_alembic_config(url), "head")


def build_alembic_config(url: str) -> Config:
    """Return the settings of Alembic for one database."""
    config = Config(_ALEMBIC_INI)
    config.attributes["url"] = url
    return config


def is_catalog_object(
    name: str | None, kind: str, parent_names: object
) -> bool:
    """Tell whether the model in `tables.py` describes this object."""
    del parent_names
    return not (
        kind == "table" and name is not None and name.startswith(_QUEUE_PREFIX)
    )
