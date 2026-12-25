"""Connect to the database and bring its schema up to date."""

from pathlib import Path
from typing import Final

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine, make_url

_ALEMBIC_INI: Final = Path(__file__).with_name("alembic.ini")
# Procrastinate has its own tables. Their SQL is in a migration of its own.
_QUEUE_PREFIX: Final = "procrastinate_"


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
