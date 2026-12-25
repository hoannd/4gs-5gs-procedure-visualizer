import os
from collections.abc import Iterator
from uuid import uuid4

import pytest
from sqlalchemy import Engine, make_url, text

from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.tables import metadata


@pytest.fixture(scope="session")
def server_url() -> str:
    url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not url:
        pytest.fail("start these tests with `make test-database`")
    return url


@pytest.fixture
def empty_database_url(server_url: str) -> Iterator[str]:
    yield from _create_database(server_url)


@pytest.fixture(scope="session")
def database_url(server_url: str) -> Iterator[str]:
    """Return the URL of a database that has all migrations."""
    for url in _create_database(server_url):
        migrate_database(url)
        yield url


@pytest.fixture
def engine(database_url: str) -> Iterator[Engine]:
    engine = build_engine(database_url)
    yield engine
    names = ", ".join(metadata.tables)
    with engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {names}"))
    engine.dispose()


def _create_database(server_url: str) -> Iterator[str]:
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
