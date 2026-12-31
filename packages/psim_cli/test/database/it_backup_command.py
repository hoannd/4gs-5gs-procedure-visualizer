"""Run `psim backup` and `psim restore` around the real dumps."""

import json
import os
import subprocess
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML
from sqlalchemy import Engine, make_url, text
from typer.testing import CliRunner

from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_audit_events_adapter import (
    PostgresAuditEventsAdapter,
)
from psim_adapters.system_time_adapter import SystemTimeAdapter
from psim_adapters.test.database.temporary_database import (
    allow_audit_changes,
    create_database,
)
from psim_cli.main import app
from psim_core.test.audit_samples import ENTRY

pytestmark = pytest.mark.integration

ROOT = Path(__file__).parents[4]
PSEUDONYMS_FILE = "keys/pseudonyms/t1"


@pytest.fixture
def database_url(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-database`")
    for url in create_database(server_url):
        migrate_database(url)
        monkeypatch.setenv("PSIM_DATABASE_URL", url)
        yield url


@pytest.fixture
def engine(database_url: str) -> Iterator[Engine]:
    engine = build_engine(database_url)
    yield engine
    engine.dispose()


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    for name in (
        "vault/t1/merged.pcapng",
        "packs/p1/pack.json",
        PSEUDONYMS_FILE,
    ):
        _write(tmp_path / "data" / name)
    return tmp_path / "data"


def _write(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(path.name, encoding="ascii")


def _read_image() -> str:
    lines = (ROOT / "deploy/versions.env").read_text("utf-8").splitlines()
    (image,) = (
        line.partition("=")[2]
        for line in lines
        if line.startswith("POSTGRES_IMAGE=")
    )
    return image


def _run_in_postgres(target: Path, url: str, *command: str) -> str:
    """Run a command as the service `backup-database` does."""
    address = make_url(url)
    # The test server lets everybody in, so any password is good.
    password = target.parent / "password"
    password.write_text("none", encoding="ascii")
    result = subprocess.run(  # noqa: S603 - fixed program, no shell
        [
            *("docker", "run", "--rm", "--network", "host"),
            *("--user", f"{os.getuid()}:{os.getgid()}"),
            *("--volume", f"{target}:/backup"),
            *("--volume", f"{password}:/run/secrets/database_password:ro"),
            *("--env", f"PGHOST={address.host}"),
            *("--env", f"PGPORT={address.port}"),
            *("--env", f"PGUSER={address.username}"),
            *("--env", f"PGDATABASE={address.database}"),
            *("--entrypoint", command[0], _read_image(), *command[1:]),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


def _dump(target: Path, url: str) -> None:
    compose: Any = YAML(typ="safe").load(
        (ROOT / "deploy/compose/compose.yaml").read_text("utf-8")
    )
    service = compose["services"]["backup-database"]
    # Compose writes one dollar sign for two.
    script = service["command"][0].replace("$$", "$")
    _run_in_postgres(target, url, *service["entrypoint"], script)


def _set_day(monkeypatch: pytest.MonkeyPatch, day: int) -> str:
    now = datetime(2026, 12, 1, 2, tzinfo=UTC) + timedelta(days=day)
    monkeypatch.setattr(SystemTimeAdapter, "read", lambda _: now)
    return now.strftime("%Y%m%dT%H%M%SZ")


def test_given_two_days_when_backed_up_then_record_and_only_new_files(
    engine: Engine,
    database_url: str,
    data_dir: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / "backup"
    target.mkdir()
    command = ["backup", str(target), f"--data-dir={data_dir}", "--by=daily"]
    # Alone, the command must not close a backup without a database.
    alone = CliRunner().invoke(app, command)
    assert "no complete dump" in str(alone.exception)

    log = PostgresAuditEventsAdapter(engine)
    last = [log.store(ENTRY) for _ in range(3)][-1]
    first_name = _set_day(monkeypatch, 0)
    _dump(target, database_url)
    first = CliRunner().invoke(app, command)
    assert first.exit_code == 0, first.stderr
    assert first.stdout == f"{first_name} 3:{last.hash}\n"

    _write(data_dir / "packs/p2/pack.json")
    second_name = _set_day(monkeypatch, 1)
    _dump(target, database_url)
    second = CliRunner().invoke(app, command)
    assert second.exit_code == 0, second.stderr

    old, new = (
        json.loads((target / "backups" / name / "record.json").read_bytes())
        for name in (first_name, second_name)
    )
    assert old["started_at"] == "2026-12-01T02:00:00Z"
    assert old["audit_anchor"] == {"seq": 3, "hash": last.hash}
    assert [(item["path"], item["is_new"]) for item in old["files"]] == [
        ("packs/p1/pack.json", True),
        ("vault/t1/merged.pcapng", True),
    ]
    assert [(item["path"], item["is_new"]) for item in new["files"]] == [
        ("packs/p1/pack.json", False),
        ("packs/p2/pack.json", True),
        ("vault/t1/merged.pcapng", False),
    ]
    # The second log also has the two events of the first backup.
    assert new["audit_anchor"]["seq"] == 5
    assert not list(target.rglob("*pseudonyms*"))

    # The dump has the event of the anchor, so a restored log fits to it.
    rows = _run_in_postgres(
        target,
        database_url,
        *("pg_restore", "--data-only", "--table=audit_event", "--file=-"),
        f"/backup/backups/{second_name}/psim.dump",
    )
    assert new["audit_anchor"]["hash"] in rows


def test_given_cut_log_when_backed_up_then_backup_and_code_1(
    engine: Engine,
    database_url: str,
    data_dir: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / "backup"
    target.mkdir()
    command = ["backup", str(target), f"--data-dir={data_dir}", "--by=daily"]
    log = PostgresAuditEventsAdapter(engine)
    for _ in range(3):
        log.store(ENTRY)
    _set_day(monkeypatch, 0)
    _dump(target, database_url)
    assert CliRunner().invoke(app, command).exit_code == 0

    with engine.begin() as connection:
        allow_audit_changes(connection)
        connection.execute(text("DELETE FROM audit_event WHERE event_id > 2"))
    name = _set_day(monkeypatch, 1)
    _dump(target, database_url)
    result = CliRunner().invoke(app, command)

    assert result.exit_code == 1
    assert "event 3 is not the event of the anchor" in result.stderr
    assert (target / "backups" / name / "record.json").is_file()


def _load(target: Path, server_url: str, name: str) -> Iterator[str]:
    """Load a dump into a new database, as `restore.sh` does."""
    for url in create_database(server_url):
        _run_in_postgres(
            target,
            url,
            *("pg_restore", "--single-transaction", "--no-owner"),
            f"--dbname={make_url(url).database}",
            f"/backup/backups/{name}/psim.dump",
        )
        yield url


def test_given_lost_server_when_restored_then_checked_and_age_known(
    engine: Engine,
    database_url: str,
    data_dir: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / "backup"
    target.mkdir()
    log = PostgresAuditEventsAdapter(engine)
    log.store(ENTRY)
    name = _set_day(monkeypatch, 0)
    _dump(target, database_url)
    runner = CliRunner()
    by = "--by=admin"
    saved = runner.invoke(
        app, ["backup", str(target), f"--data-dir={data_dir}", by]
    )
    assert saved.exit_code == 0, saved.stderr
    anchor = saved.stdout.split()[1]
    assert runner.invoke(app, ["backup-age"]).exit_code == 0

    new_dir = tmp_path / "new"
    for area in ("vault", "packs"):
        (new_dir / area).mkdir(parents=True)
    command = [str(target), f"--data-dir={new_dir}"]
    files = runner.invoke(app, ["restore", "files", *command])
    assert (files.exit_code, files.stdout) == (0, f"{name}\n"), files.stderr
    assert (new_dir / "vault/t1/merged.pcapng").is_file()
    assert not list(new_dir.rglob("*pseudonyms*"))

    for url in _load(target, os.environ["PSIM_TEST_DATABASE_URL"], name):
        monkeypatch.setenv("PSIM_DATABASE_URL", url)
        check = ["restore", "check", *command, f"--backup={name}", by]
        good = runner.invoke(app, [*check, f"--anchor={anchor}"])
        assert good.exit_code == 0, good.stderr

        (new_dir / "packs/p1/pack.json").write_text("x")
        bad = runner.invoke(app, [*check, f"--anchor=2:{'0' * 64}"])
        assert bad.exit_code == 1
        assert "packs/p1/pack.json is damaged" in bad.stderr
        assert "event 2 is not the event of the anchor" in bad.stderr

        # The dump is older than the end of its backup. So the age starts
        # with the first event, and the new server soon asks for a backup.
        _set_day(monkeypatch, 40)
        age = runner.invoke(app, ["backup-age"])
        assert age.exit_code == 1
        assert age.stdout.startswith("no backup in")
