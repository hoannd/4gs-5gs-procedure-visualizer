import os
from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, text

from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.tables import metadata
from psim_adapters.test.database.temporary_database import (
    allow_audit_changes,
    create_database,
)


@pytest.fixture(scope="session")
def server_url() -> str:
    url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not url:
        pytest.fail("start these tests with `make test-database`")
    return url


@pytest.fixture
def empty_database_url(server_url: str) -> Iterator[str]:
    yield from create_database(server_url)


@pytest.fixture(scope="session")
def database_url(server_url: str) -> Iterator[str]:
    """Return the URL of a database that has all migrations."""
    for url in create_database(server_url):
        migrate_database(url)
        yield url


@pytest.fixture
def engine(database_url: str) -> Iterator[Engine]:
    engine = build_engine(database_url)
    yield engine
    names = ", ".join(metadata.tables)
    with engine.begin() as connection:
        # Only the owner of the table can stop the guard of the audit log.
        allow_audit_changes(connection)
        connection.execute(text(f"TRUNCATE {names}"))
        connection.execute(
            text(
                "ALTER TABLE audit_event "
                "ENABLE ALWAYS TRIGGER audit_event_append_only"
            )
        )
    engine.dispose()
