import json
from pathlib import Path

import pytest

from build_static_site import run

REV = "c0ffee123456"


@pytest.fixture
def arguments(tmp_path: Path) -> list[str]:
    scenario = tmp_path / "publish" / "scenario" / REV
    spec = tmp_path / "publish" / "spec" / REV
    app = tmp_path / "dist"
    for directory in (scenario, spec, app):
        directory.mkdir(parents=True)
    index = {
        "schema_version": 1,
        "content_rev": REV,
        "story": None,
        "topologies": [],
        "states": None,
        "variants": [
            {
                "variant": "4g/3a",
                "path": "4g/3a.json",
                "title": {"vi": "S1 Release"},
                "summary": {"vi": "S1 Release"},
                "scope": "P1",
                "before": {"ecm": "ECM-CONNECTED"},
                "after": {"ecm": "ECM-IDLE"},
                "screens": ["main"],
            }
        ],
    }
    (scenario / "index.json").write_text(json.dumps(index))
    (spec / "index.json").write_text("{}")
    (app / "index.html").write_text("<!doctype html>")
    return [
        f"--publish-dir={tmp_path / 'publish'}",
        f"--content-rev={REV}",
        f"--app-dir={app}",
        f"--site-dir={tmp_path / 'site'}",
    ]


def test_given_built_parts_when_run_then_site_is_complete(
    tmp_path: Path, arguments: list[str]
) -> None:
    assert run(arguments) == 0

    static = tmp_path / "site" / "static"
    assert (tmp_path / "site" / "index.html").is_file()
    assert (static / "scenario" / REV / "index.json").is_file()
    assert (static / "spec" / REV / "index.json").is_file()
    current = json.loads((static / "current.json").read_text())
    evidence = json.loads((static / "evidence" / "index.json").read_text())
    assert current["content_rev"] == REV
    assert current["evidence_version"] == evidence["version"]
    assert evidence["variants"] == {"4g/3a": {"default": None, "packs": []}}


def test_given_old_site_when_run_then_replaced(
    tmp_path: Path, arguments: list[str]
) -> None:
    assert run(arguments) == 0
    old = tmp_path / "site" / "static" / "old.json"
    old.touch()

    assert run(arguments) == 0
    assert not old.exists()


def test_given_other_directory_when_run_then_kept(
    tmp_path: Path,
    arguments: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    note = tmp_path / "site" / "note.txt"
    note.parent.mkdir()
    note.touch()

    assert run(arguments) == 1
    assert note.exists()
    assert "not a site of this tool" in capsys.readouterr().err


def test_given_no_build_when_run_then_error(
    arguments: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    assert run([*arguments, "--content-rev=none"]) == 1
    assert "no directory" in capsys.readouterr().err


def test_given_published_packs_when_run_then_copied_with_their_index(
    tmp_path: Path, arguments: list[str]
) -> None:
    pack = tmp_path / "publish" / "evidence" / "ep-0123456789ab-1"
    pack.mkdir(parents=True)
    (pack / "pack.json").write_text("{}")
    index = {"schema_version": 1, "version": 7, "variants": {}}
    (pack.parent / "index.json").write_text(json.dumps(index))

    assert run(arguments) == 0

    static = tmp_path / "site" / "static"
    assert (static / "evidence" / pack.name / "pack.json").is_file()
    assert json.loads((static / "evidence/index.json").read_text()) == index
    current = json.loads((static / "current.json").read_text())
    assert current["evidence_version"] == 7


def test_given_raw_pack_when_run_then_no_site(
    tmp_path: Path,
    arguments: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    pack = {
        "pack_id": "ep-000000000001-1",
        "outcome": "success::normal",
        "privacy_profile": "raw",
        "content_rev": REV,
        "counts": {},
    }
    index = {
        "schema_version": 1,
        "version": 1,
        "variants": {"4g/3a": {"default": None, "packs": [pack]}},
    }
    evidence = tmp_path / "publish" / "evidence"
    evidence.mkdir()
    (evidence / "index.json").write_text(json.dumps(index))

    assert run(arguments) == 1
    assert "real values: ep-000000000001-1" in capsys.readouterr().err
    assert not (tmp_path / "site").exists()
