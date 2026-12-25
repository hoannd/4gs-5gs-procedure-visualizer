"""Alembic runs this file for each command."""

import os

from alembic import context

from psim_adapters.postgres.database import build_engine, is_catalog_object
from psim_adapters.postgres.tables import metadata


def _run_migrations() -> None:
    url = context.config.attributes.get("url") or os.environ.get(
        "PSIM_DATABASE_URL"
    )
    if not url:
        raise SystemExit("set PSIM_DATABASE_URL")
    engine = build_engine(url)
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=metadata,
                include_name=is_catalog_object,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


_run_migrations()
