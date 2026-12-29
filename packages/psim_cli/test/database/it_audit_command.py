"""Run `psim audit verify` on a real audit log."""

import os
from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, text
from typer.testing import CliRunner

from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_audit_events_adapter import (
    PostgresAuditEventsAdapter,
)
from psim_adapters.test.database.temporary_database import (
    allow_audit_changes,
    create_database,
)
from psim_cli.main import app
from psim_core.test.audit_samples import ENTRY

pytestmark = pytest.mark.integration


@pytest.fixture
def engine(monkeypatch: pytest.MonkeyPatch) -> Iterator[Engine]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-database`")
    for url in create_database(server_url):
        migrate_database(url)
        monkeypatch.setenv("PSIM_DATABASE_URL", url)
        engine = build_engine(url)
        yield engine
        engine.dispose()


def test_given_log_when_verified_then_anchor_or_wrong_event(
    engine: Engine,
) -> None:
    command = ["audit", "verify"]
    empty = CliRunner().invoke(app, command)
    assert (empty.exit_code, empty.stdout) == (0, "")

    log = PostgresAuditEventsAdapter(engine)
    last = [log.store(ENTRY) for _ in range(3)][-1]
    good = CliRunner().invoke(app, command)
    anchor = good.stdout.strip()
    assert (good.exit_code, anchor) == (0, f"3:{last.hash}")
    assert (
        CliRunner().invoke(app, [*command, "--anchor", anchor]).exit_code == 0
    )

    with engine.begin() as connection:
        allow_audit_changes(connection)
        connection.execute(
            text("UPDATE audit_event SET actor = 'x' WHERE event_id = 2")
        )
        connection.execute(text("DELETE FROM audit_event WHERE event_id = 3"))
    bad = CliRunner().invoke(app, [*command, "--anchor", anchor])
    assert bad.exit_code == 1
    assert bad.stderr.splitlines()[:2] == [
        "event 2 was changed",
        "event 3 is not the event of the anchor",
    ]


@pytest.mark.parametrize("anchor", ["3", "x:00", f"0:{'0' * 64}", "3:zz"])
def test_given_wrong_anchor_when_verified_then_code_2(anchor: str) -> None:
    result = CliRunner().invoke(app, ["audit", "verify", "--anchor", anchor])

    assert result.exit_code == 2
