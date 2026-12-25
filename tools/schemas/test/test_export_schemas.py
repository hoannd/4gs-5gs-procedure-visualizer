import json
from pathlib import Path

import pytest

from export_schemas import run


def test_given_old_file_when_run_then_directory_has_only_schemas(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "old-1.json").write_text("{}")

    assert run([str(tmp_path)]) == 0

    names = {path.name for path in tmp_path.iterdir()}
    assert "decode-manifest-1.json" in names
    assert "old-1.json" not in names
    assert len(capsys.readouterr().out.splitlines()) == len(names)
    for path in tmp_path.iterdir():
        assert json.loads(path.read_text())["$id"].endswith(path.name)


def test_given_missing_directory_when_run_then_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run([str(tmp_path / "none")]) == 1
    assert "no directory" in capsys.readouterr().err
