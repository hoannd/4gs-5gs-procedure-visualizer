"""Run the review of a pack with the commands, on a real catalog."""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Final
from zipfile import ZipFile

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
from psim_core.model.errors import (
    AccessDeniedError,
    InputDataError,
    NotFoundError,
    PsimError,
    SamePersonError,
)
from psim_core.model.vocabulary import AuditResult, ReviewCheck
from psim_core.test.evidence_stages import (
    CONTENT_REV,
    build_fake_stages,
    store_content,
)
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST

pytestmark = pytest.mark.integration

REVISION: Final = f"--content-rev={CONTENT_REV}"
OTHER_REV: Final = "c0ffee222222"
_PACK_ID: Final = f"ep-{INPUTS.trace_id.removeprefix('sha256:')[:12]}-1"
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


def test_given_reviewer_when_second_account_approves_then_refused(
    engine: Engine, instance_id: str
) -> None:
    approve = ("review", "approve", instance_id, REVISION, *CHECKS)
    _answer("review", "submit", instance_id, REVISION, "--by=custodian01")
    pack_id = _answer(*approve, "--by=reviewer02")
    assert _answer("reviewer", "show") == "reviewer02"

    for command in (
        ("publish", pack_id),
        ("review", "return", instance_id, REVISION, "--comment=no"),
        approve,
    ):
        failure = _fail(*command, "--by=reviewer09")
        assert isinstance(failure, AccessDeniedError)
        assert "only one" in str(failure)
    (event,) = PostgresAuditEventsAdapter(engine).retrieve_newest(
        AuditQuery(result=AuditResult.DENIED, limit=1)
    )
    assert event.content["actor"] == "reviewer09"

    change = ("reviewer", "change", "reviewer09", "--by=admin03")
    _answer(*change, "--reason=the first one left")
    assert _answer("publish", pack_id, "--by=reviewer09") == pack_id
    assert isinstance(
        _fail("pack", "withdraw", pack_id, "--reason=x", "--by=reviewer02"),
        AccessDeniedError,
    )


def test_given_four_eyes_when_own_pack_approved_then_refused(
    instance_id: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PSIM_FOUR_EYES", "on")
    approve = ("review", "approve", instance_id, REVISION, *CHECKS)
    _answer("review", "submit", instance_id, REVISION, "--by=custodian01")

    failure = _fail(*approve, "--by=custodian01")
    assert isinstance(failure, SamePersonError)
    assert isinstance(_fail("publish", _PACK_ID), NotFoundError)

    assert _answer(*approve, "--by=reviewer02") == _PACK_ID
    # With the switch, there can be more than one reviewer.
    assert _answer("publish", _PACK_ID, "--by=reviewer09") == _PACK_ID


def test_given_wrong_four_eyes_when_approved_then_refused(
    instance_id: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PSIM_FOUR_EYES", "yes")
    failure = _fail("review", "submit", instance_id, REVISION)
    assert "PSIM_FOUR_EYES" in str(failure)


def test_given_published_pack_when_changed_then_each_change_in_log(
    engine: Engine, instance_id: str, tmp_path: Path
) -> None:
    store_content(FilesystemArtifactsAdapter(tmp_path), OTHER_REV)
    assert _answer("pack", "list") == ""
    _answer("review", "submit", instance_id, REVISION, "--by=custodian01")
    by = "--by=reviewer02"
    _answer("review", "approve", instance_id, REVISION, *CHECKS, by)
    _answer("publish", _PACK_ID, "--label=lab run", by)
    assert _answer("pack", "list").split("\t") == [
        "4g/3a",
        _PACK_ID,
        "default",
        "published",
        "success::normal",
        "pseudonymized",
        CONTENT_REV,
        "lab run",
    ]

    chosen = _run("pack", "set-default", _PACK_ID, by)
    assert chosen.stdout == f"{_PACK_ID}\n"
    assert "nothing to do" in chosen.stderr
    activate = ("content", "activate", OTHER_REV, "--by=admin03")
    assert _answer(*activate) == OTHER_REV
    pointer = tmp_path / "publish" / "current.json"
    assert OTHER_REV in pointer.read_text(encoding="utf-8")
    assert "nothing to do" in _run(*activate).stderr
    withdraw = ("pack", "withdraw", _PACK_ID, by)
    assert _run(*withdraw).exit_code == 2
    _answer(*withdraw, "--reason=wrong message in s2")
    assert _answer("pack", "list") == ""

    log = PostgresAuditEventsAdapter(engine)
    newest = log.retrieve_newest(AuditQuery(limit=2))
    assert [
        (event.content["actor"], event.content["action"]) for event in newest
    ] == [("reviewer02", "withdraw_pack"), ("admin03", "activate_content")]
    assert newest[0].content["reason"] == "wrong message in s2"
    assert _run("audit", "verify").exit_code == 0


def test_given_published_pack_when_exported_then_file_and_event(
    engine: Engine, instance_id: str, tmp_path: Path
) -> None:
    _answer("review", "submit", instance_id, REVISION, "--by=custodian01")
    by = "--by=reviewer02"
    _answer("review", "approve", instance_id, REVISION, *CHECKS, by)
    _answer("publish", _PACK_ID, by)
    site = tmp_path / "app" / "site"
    site.mkdir(parents=True)
    (site / "index.html").write_text("<!doctype html>")
    target = tmp_path / "copy.zip"
    export = ("pack", "export", str(target), f"--app-dir={site.parent}")
    options = (f"--pack={_PACK_ID}", "--without-spec")
    denied = _fail(*export, *options, "--by=reviewer09")
    assert isinstance(denied, AccessDeniedError)
    assert not target.exists()

    result = _run(*export, *options, by)

    assert (result.exit_code, result.stdout) == (0, f"{target}\n")
    assert f"content {CONTENT_REV}, packs {_PACK_ID}" in result.stderr
    with ZipFile(target) as archive:
        config = archive.read("psim-portable/site/config.json")
        names = archive.namelist()
    assert b'"reference"' in config
    assert (
        f"psim-portable/site/static/evidence/{_PACK_ID}/bindings.json" in names
    )
    assert _read_details(engine, "export_packs") == {
        "packs": _PACK_ID,
        "has_spec_ies": False,
    }


def test_given_raw_profile_when_approved_then_not_published(
    engine: Engine, instance_id: str, tmp_path: Path
) -> None:
    approve = ("review", "approve", instance_id, REVISION, *CHECKS)
    raw = "--privacy-profile=raw"
    _answer("review", "submit", instance_id, REVISION, "--by=custodian01")
    assert "reason" in str(_fail(*approve, raw))

    pack_id = _answer(*approve, raw, "--reason=the lab needs the numbers")

    details = _read_details(engine, "approve_pack")
    assert isinstance(details, dict)
    assert details["privacy_profile"] == "raw"
    assert _read_details(engine, "choose_raw_profile") == {}
    assert "real values" in str(_fail("publish", pack_id))
    assert not (tmp_path / "publish" / "evidence").exists()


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
