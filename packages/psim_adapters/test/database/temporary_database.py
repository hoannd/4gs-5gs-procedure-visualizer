"""Make an empty database for one test."""

from collections.abc import Iterator
from uuid import uuid4

from sqlalchemy import make_url, text

from psim_adapters.postgres.database import build_engine


def create_database(server_url: str) -> Iterator[str]:
    """Yield the URL of a new database, and drop it at the end."""
    name = f"psim_test_{uuid4().hex}"
    server = build_engine(server_url).execution_options(
        isolation_level="AUTOCOMMIT"
    )
    with server.connect() as connection:
        connection.execute(text(f"CREATE DATABASE {name}"))
    url = make_url(server_url).set(database=name)
    yield url.render_as_string(hide_password=False)
    with server.connect() as connection:
        connection.execute(text(f"DROP DATABASE {name} WITH (FORCE)"))
    server.dispose()
