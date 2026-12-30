import io
from pathlib import Path

import pytest

from scan_log import run

ROOT = Path(__file__).resolve().parents[3]
TRACE = ROOT / "test/golden/lab/4g/3a"
CLEAN = '{"message": "the stage is complete", "job_id": 7}\n'
# A TMSI of the test SIM and a node of the lab.
ARGUMENTS = [
    str(TRACE),
    f"--content-dir={ROOT / 'content'}",
    "--expect=the stage is complete",
]


def _scan(monkeypatch: pytest.MonkeyPatch, text: str, *traces: Path) -> int:
    monkeypatch.setattr("sys.stdin", io.StringIO(text))
    return run([*map(str, traces), *ARGUMENTS])


def test_given_clean_log_when_scanned_then_success(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert _scan(monkeypatch, CLEAN) == 0


@pytest.mark.parametrize(
    "value", ["10.40.0.12", "001010000000001", "imsi-001010000000001"]
)
def test_given_real_value_when_scanned_then_line_without_value(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    value: str,
) -> None:
    text = f'{CLEAN}{{"message": "the peer {value} is new"}}\n'

    assert _scan(monkeypatch, text, ROOT / "test/golden/lab/4g/1a") == 1

    error = capsys.readouterr().err
    assert "line 2" in error
    assert value not in error


def test_given_log_without_work_when_scanned_then_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert _scan(monkeypatch, '{"message": "ready"}\n') == 1
