import json
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from publish_lab_evidence import run

HANDOVER = """\
source: {source}
variant: 4g/3a
files:
  - {{name: core.pcap}}
keys: {{tls: {tls}}}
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
    (directory / "handover.yaml").write_text(
        HANDOVER.format(source="lab", tls="none")
    )
    (directory / "topology.yaml").write_text("schema_version: 1\nnodes: []\n")
    return directory


def _run(golden: Path, trace: str = "") -> int:
    return run(
        [
            trace or str(golden),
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
    monkeypatch.setattr(subprocess, "run", psim)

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
        "review",
        "review",
        "publish",
    ]
    submit, approve, publish = psim.calls[-3:]
    assert (submit[1], submit[-1]) == ("submit", "--by=publish_lab_evidence.py")
    assert approve[1] == "approve"
    assert approve[-1] == publish[-1] == "--by=reviewer02"
    topology = golden.parents[1] / "data" / "topology" / "4g-3a.json"
    assert json.loads(topology.read_text())["trace"] == "ingest-id"
    assert capsys.readouterr().out == "publish-id\n"


def test_given_variant_when_run_then_that_one_is_published(
    golden: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    psim = _FakePsim()
    monkeypatch.setattr(subprocess, "run", psim)

    assert _run(golden, f"{golden}=4g/4a") == 0

    detect = next(call for call in psim.calls if call[0] == "detect")
    assert detect[-1] == "--variant=4g/4a"
    assert "--label=4g/3a" in psim.calls[-1]


def test_given_key_log_when_run_then_two_stages_use_it(
    golden: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    psim = _FakePsim()
    monkeypatch.setattr(subprocess, "run", psim)
    (golden / "handover.yaml").write_text(
        HANDOVER.format(source="lab", tls="sbi.keys")
    )

    assert _run(golden) == 0

    (key,) = (call for call in psim.calls if call[0] == "key")
    assert key[-2:] == ["ingest-id", str(golden / "keys" / "sbi.keys")]
    with_key = [call[0] for call in psim.calls if "--key=key-id" in call]
    assert with_key == ["probe", "decipher"]


def test_given_stage_that_fails_when_run_then_stops(
    golden: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    psim = _FakePsim(fail_at="detect")
    monkeypatch.setattr(subprocess, "run", psim)

    assert _run(golden) == 1

    assert psim.calls[-1][0] == "detect"
    assert "psim detect failed" in capsys.readouterr().err


def test_given_real_trace_when_run_then_refused(
    golden: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    psim = _FakePsim()
    monkeypatch.setattr(subprocess, "run", psim)
    (golden / "handover.yaml").write_text(
        HANDOVER.format(source="real", tls="none")
    )

    assert _run(golden) == 1

    assert [call[0] for call in psim.calls] == ["database"]
    assert "not a lab trace" in capsys.readouterr().err


def test_given_two_traces_when_run_together_then_published_in_their_order(
    golden: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    psim = _FakePsim()
    monkeypatch.setattr(subprocess, "run", psim)

    traces = [f"{golden}=4g/3a", f"{golden}=4g/4a", f"{golden}=4g/5a"]
    status = run(
        [
            *traces,
            "--processes=3",
            f"--data-dir={golden.parents[1] / 'data'}",
            "--content-rev=c0ffee1",
            "--approved-by=reviewer02",
        ]
    )

    assert status == 0
    names = [call[0] for call in psim.calls]
    # The index of the packs has one writer, after all reviews.
    assert names[-3:] == ["publish"] * 3
    assert names.count("review") == 6
