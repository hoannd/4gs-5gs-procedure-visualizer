"""Run the review of a pack with the commands, on a real catalog."""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Final

import pytest
from sqlalchemy import Engine
from typer.testing import CliRunner, Result

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_audit_events_adapter import (
    PostgresAuditEventsAdapter,
)
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.test.database.temporary_database import create_database
from psim_cli.main import app
from psim_core.model.audit import AuditQuery
from psim_core.model.errors import InputDataError, NotFoundError, PsimError
from psim_core.model.vocabulary import ReviewCheck
from psim_core.test.evidence_stages import CONTENT_REV, build_fake_stages
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST

pytestmark = pytest.mark.integration

REVISION: Final = f"--content-rev={CONTENT_REV}"
CHECKS: Final = tuple(f"--check={check}" for check in ReviewCheck)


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


@pytest.fixture
def instance_id(
    engine: Engine, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> str:
    monkeypatch.setenv("PSIM_DATA_DIR", str(tmp_path))
    stages = build_fake_stages(
        tmp_path,
        FilesystemArtifactsAdapter(tmp_path),
        PostgresCatalogEntriesAdapter(engine),
    )
    return stages.prepare_pack(PLAIN_MANIFEST.manifest_id)


def _run(*arguments: str) -> Result:
    return CliRunner().invoke(app, arguments)


def _answer(*arguments: str) -> str:
    result = _run(*arguments)
    assert result.exit_code == 0, result.output
    return result.stdout.strip()


def _fail(*arguments: str) -> BaseException | None:
    result = _run(*arguments)
    assert isinstance(result.exception, PsimError), result.output
    return result.exception


def _read_details(engine: Engine, action: str) -> object:
    (event,) = PostgresAuditEventsAdapter(engine).retrieve_newest(
        AuditQuery(action=action, limit=1)
    )
    return event.content["details"]


def test_given_bindings_when_not_approved_then_nothing_to_publish(
    instance_id: str, tmp_path: Path
) -> None:
    published = tmp_path / "publish" / "evidence"
    pack_id = f"ep-{INPUTS.trace_id.removeprefix('sha256:')[:12]}-1"

    # Before the review, while it waits, and after the reviewer said no.
    assert isinstance(_fail("publish", pack_id), NotFoundError)
    _answer("review", "submit", instance_id, REVISION, "--by=custodian01")
    assert isinstance(_fail("publish", pack_id), NotFoundError)
    _answer(
        "review", "return", instance_id, REVISION, "--comment=wrong message"
    )
    assert isinstance(_fail("publish", pack_id), NotFoundError)

    # Also a pack that lost its approval stays away from the viewers.
    _answer("review", "submit", instance_id, REVISION, "--by=custodian01")
    assert _answer("review", "approve", instance_id, REVISION, *CHECKS) == (
        pack_id
    )
    _answer("review", "return", instance_id, REVISION, "--comment=no")
    assert isinstance(_fail("publish", pack_id), InputDataError)

    assert not published.exists()


@pytest.mark.parametrize(
    ("approver", "expected"), [("custodian01", True), ("reviewer02", False)]
)
def test_given_approver_when_pack_published_then_log_tells_self_approval(
    engine: Engine,
    instance_id: str,
    tmp_path: Path,
    approver: str,
    *,
    expected: bool,
) -> None:
    by = f"--by={approver}"
    _answer("review", "submit", instance_id, REVISION, "--by=custodian01")
    failure = _fail("review", "approve", instance_id, REVISION, *CHECKS[1:], by)
    assert "variant" in str(failure)

    pack_id = _answer("review", "approve", instance_id, REVISION, *CHECKS, by)

    details = _read_details(engine, "approve_pack")
    assert isinstance(details, dict)
    assert (details["pack"], details["self_approved"]) == (pack_id, expected)
    assert _answer("publish", pack_id, by) == pack_id
    place = tmp_path / "publish" / "evidence" / pack_id / "pack.json"
    assert f'"approved_by": "{approver}"' in place.read_text(encoding="utf-8")
    assert _run("audit", "verify").exit_code == 0


def test_given_review_when_shown_then_state_and_eight_questions(
    instance_id: str,
) -> None:
    show = ("review", "show", instance_id, REVISION)
    assert _answer(*show).startswith("draft: ")
    _answer("review", "submit", instance_id, REVISION, "--by=custodian01")

    lines = _answer(*show).splitlines()

    assert lines[0] == "submitted: prepared by custodian01"
    questions = [line for line in lines[1:] if not line.startswith(" ")]
    assert [line.split(":")[0] for line in questions] == list(ReviewCheck)
    assert "  office: Office" in lines
