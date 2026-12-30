"""Run `psim content` and `psim pack` on files that the stages made."""

from pathlib import Path

import pytest
from typer.testing import CliRunner, Result

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_cli.main import app
from psim_core.test.evidence_stages import (
    CONTENT_REV,
    build_fake_stages,
    build_request,
    store_content,
)
from psim_core.test.pipeline_samples import PLAIN_MANIFEST

OTHER_REV = "c0ffee222222"


@pytest.fixture
def data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("PSIM_DATA_DIR", str(tmp_path))
    return tmp_path


def _run(*arguments: str) -> Result:
    return CliRunner().invoke(app, arguments)


def test_given_two_builds_when_other_activated_then_pointer_moves(
    data: Path,
) -> None:
    artifacts = FilesystemArtifactsAdapter(data)
    store_content(artifacts, CONTENT_REV)
    store_content(artifacts, OTHER_REV)
    assert _run("content", "activate", CONTENT_REV).exit_code == 0

    result = _run("content", "activate", OTHER_REV)

    assert (result.exit_code, result.stdout) == (0, f"{OTHER_REV}\n")
    pointer = (data / "publish" / "current.json").read_text(encoding="utf-8")
    assert OTHER_REV in pointer
    again = _run("content", "activate", OTHER_REV)
    assert "nothing to do" in again.stderr


def test_given_published_pack_when_listed_then_one_line(data: Path) -> None:
    assert _run("pack", "list").stdout == ""
    stages = build_fake_stages(data, FilesystemArtifactsAdapter(data))
    instance_id = stages.prepare_pack(PLAIN_MANIFEST.manifest_id)
    pack_id = stages.publish.execute(
        build_request(instance_id, label="lab run")
    ).identifier

    result = _run("pack", "list")

    (line,) = result.stdout.splitlines()
    assert line.split("\t") == [
        "4g/3a",
        pack_id,
        "default",
        "published",
        "success::normal",
        "pseudonymized",
        CONTENT_REV,
        "lab run",
    ]
    chosen = _run("pack", "set-default", pack_id)
    assert chosen.stdout == f"{pack_id}\n"
    assert "nothing to do" in chosen.stderr
