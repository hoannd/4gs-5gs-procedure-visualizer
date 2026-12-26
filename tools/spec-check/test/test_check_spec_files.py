import hashlib
from pathlib import Path

import pytest

from check_spec_files import run

DATA = b"spec"


def _write_sources(directory: Path, sha256: str) -> list[str]:
    path = directory / "sources.yaml"
    path.write_text(
        "schema_version: 1\n"
        "baseline_release: 19\n"
        "sources:\n"
        "  - doc: TS 23.401\n"
        "    version: 19.2.0\n"
        "    file: 23401.docx\n"
        f"    sha256: '{sha256}'\n"
        "    fetched_on: '2026-12-25'\n",
        encoding="utf-8",
    )
    return ["--sources", str(path), "--spec-dir", str(directory / "specs")]


@pytest.fixture
def specs(tmp_path: Path) -> Path:
    directory = tmp_path / "specs"
    directory.mkdir()
    return directory


def test_given_right_file_when_run_then_success(
    tmp_path: Path, specs: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = _write_sources(tmp_path, hashlib.sha256(DATA).hexdigest())
    (specs / "23401.docx").write_bytes(DATA)

    assert run(args) == 0
    assert capsys.readouterr().out == "1 files are right\n"


def test_given_other_file_when_run_then_error(
    tmp_path: Path, specs: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = _write_sources(tmp_path, "0" * 64)
    (specs / "23401.docx").write_bytes(DATA)

    assert run(args) == 1
    assert "TS 23.401 19.2.0: 23401.docx: SHA-256 is" in capsys.readouterr().err


@pytest.mark.usefixtures("specs")
def test_given_no_file_when_run_then_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(_write_sources(tmp_path, "0" * 64)) == 1
    assert "the file is absent" in capsys.readouterr().err


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(None, id="absent"),
        pytest.param("sources: [", id="syntax"),
        pytest.param("schema_version: 1\n", id="contract"),
    ],
)
def test_given_bad_list_when_run_then_error(
    tmp_path: Path, text: str | None, capsys: pytest.CaptureFixture[str]
) -> None:
    args = _write_sources(tmp_path, "0" * 64)
    path = tmp_path / "sources.yaml"
    path.unlink()
    if text is not None:
        path.write_text(text)

    assert run(args) == 1
    assert capsys.readouterr().err.startswith("check_spec_files.py: ")
