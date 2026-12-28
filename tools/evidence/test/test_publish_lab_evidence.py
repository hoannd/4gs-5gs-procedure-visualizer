import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

import publish_lab_evidence
from publish_lab_evidence import run

HANDOVER = """\
source: {source}
variant: 4g/3a
files:
  - {{name: core.pcap}}
"""


class _FakePsim:
    """Answer each command with its name, or fail at one command."""

    def __init__(self, fail_at: str = "") -> None:
        self.calls: list[list[str]] = []
        self._fail_at = fail_at

    def __call__(self, command: list[str], **_: Any) -> SimpleNamespace:
        arguments = command[3:]
        self.calls.append(arguments)
        return SimpleNamespace(
            stdout=f"{arguments[0]}-id\n",
            returncode=int(arguments[0] == self._fail_at),
        )


@pytest.fixture
def golden(tmp_path: Path) -> Path:
    directory = tmp_path / "4g" / "3a"
    directory.mkdir(parents=True)
    (directory / "handover.yaml").write_text(HANDOVER.format(source="lab"))
    (directory / "topology.yaml").write_text("schema_version: 1\nnodes: []\n")
    return directory


def _run(golden: Path) -> int:
    return run(
        [
            str(golden),
            f"--data-dir={golden.parents[1] / 'data'}",
            "--content-rev=c0ffee1",
            "--approved-by=reviewer02",
        ]
    )


def test_given_lab_trace_when_run_then_nine_stages_in_order(
    golden: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    psim = _FakePsim()
    monkeypatch.setattr(publish_lab_evidence.subprocess, "run", psim)

    assert _run(golden) == 0

    assert [call[0] for call in psim.calls] == [
        "database",
        "ingest",
        "probe",
        "decipher",
        "index",
        "correlate",
        "detect",
        "bind",
        "detail",
        "publish",
    ]
    assert "--approved-by=reviewer02" in psim.calls[-1]
    topology = golden.parents[1] / "data" / "topology" / "4g-3a.json"
    assert json.loads(topology.read_text())["trace"] == "ingest-id"
    assert capsys.readouterr().out == "publish-id\n"


def test_given_stage_that_fails_when_run_then_stops(
    golden: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    psim = _FakePsim(fail_at="detect")
    monkeypatch.setattr(publish_lab_evidence.subprocess, "run", psim)

    assert _run(golden) == 1

    assert psim.calls[-1][0] == "detect"
    assert "psim detect failed" in capsys.readouterr().err


def test_given_real_trace_when_run_then_refused(
    golden: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    psim = _FakePsim()
    monkeypatch.setattr(publish_lab_evidence.subprocess, "run", psim)
    (golden / "handover.yaml").write_text(HANDOVER.format(source="real"))

    assert _run(golden) == 1

    assert [call[0] for call in psim.calls] == ["database"]
    assert "not a lab trace" in capsys.readouterr().err
