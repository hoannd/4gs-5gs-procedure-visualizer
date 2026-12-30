"""Run the commands on the example of SAD D.1.8 and on a copy with faults."""

import shutil
import sys
from pathlib import Path

import pytest

from psim_cli.main import main

EXAMPLE = Path(__file__).resolve().parents[3] / "test/content/example"
VARIANT = "scenario-packs/core/4g/case-03/3a.yaml"
REV = "0123456789ab"


class Program:
    """Call `psim` as a shell does."""

    def __init__(
        self,
        root: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        self.content = root / "content"
        self.data = root / "data"
        shutil.copytree(EXAMPLE, self.content)
        self._monkeypatch = monkeypatch
        self._capsys = capsys
        monkeypatch.setenv("PSIM_DATA_DIR", str(self.data))

    def run(self, *args: str) -> tuple[int, str, str]:
        directory = ("--content-dir", str(self.content))
        self._monkeypatch.setattr(sys, "argv", ["psim", *args, *directory])
        with pytest.raises(SystemExit) as caught:
            main()
        output = self._capsys.readouterr()
        return int(caught.value.code or 0), output.out, output.err

    def replace(self, old: str, new: str) -> None:
        path = self.content / VARIANT
        text = path.read_text(encoding="utf-8")
        assert old in text
        path.write_text(text.replace(old, new, 1), encoding="utf-8")


@pytest.fixture
def program(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> Program:
    return Program(tmp_path, monkeypatch, capsys)


def test_given_example_when_validated_then_success(program: Program) -> None:
    code, out, err = program.run("scenario", "validate")

    assert code == 0
    assert out == "valid: 1 variants and 5 Spec Entries\n"
    assert err.count("\n") == 1
    assert "warning [reference-counterpart]" in err


def test_given_fault_when_validated_then_line_of_fault(
    program: Program,
) -> None:
    program.replace("interface: S11", "interface: S12")

    code, out, err = program.run("scenario", "validate")

    assert code == 1
    assert out == ""
    assert f"{VARIANT}:54: error [meaning-interface] step s3" in err


def test_given_syntax_fault_when_validated_then_line_of_fault(
    program: Program,
) -> None:
    program.replace("scope: P1", "scope: [P1")

    code, _, err = program.run("scenario", "validate")

    assert code == 1
    assert "error [schema-syntax]" in err


def test_given_example_when_built_then_files_in_publish_root(
    program: Program,
) -> None:
    for part in ("scenario", "spec"):
        assert program.run(part, "build", "--content-rev", REV)[0] == 0

    root = program.data / "publish"
    assert (root / f"scenario/{REV}/4g/3a.json").is_file()
    assert (root / f"scenario/{REV}/index.json").is_file()
    assert len(list((root / f"spec/{REV}").iterdir())) == 6


def test_given_earlier_build_when_step_changes_meaning_then_error(
    program: Program,
) -> None:
    program.run("scenario", "build", "--content-rev", REV)
    program.replace("id: s1\n", "id: s10\n")
    program.replace("from: s1,", "from: s10,")
    program.replace("id: s9\n", "id: s1\n")
    program.replace("to: s9}", "to: s1}")

    code, _, err = program.run("scenario", "validate", "--previous", REV)

    assert code == 1
    assert "[stability-step] step s1" in err


def test_given_known_fault_when_run_then_one_line_and_code_1(
    program: Program,
) -> None:
    code, _, err = program.run("scenario", "build", "--content-rev", "main")

    assert code == 1
    assert err.startswith("psim: ")
    assert err.count("\n") == 1


def test_given_wrong_usage_when_run_then_code_2(program: Program) -> None:
    assert program.run("scenario", "build")[0] == 2


def test_given_example_when_previewed_then_mermaid(program: Program) -> None:
    code, out, _ = program.run("scenario", "preview", "4g/3a")

    assert code == 0
    assert "p1->>p2: s2 UE Context Release Request [S1-MME]\n" in out
    assert "p1->>p0: s7 RRC Connection Release [Uu] (-)\n" in out


def test_given_changed_entry_when_compared_then_report(
    program: Program,
) -> None:
    key = "s1ap.UEContextReleaseRequest"
    path = program.content / f"spec-catalog/entries/{key}.yaml"
    text = path.read_text(encoding="utf-8")
    assert "presence: M" in text
    path.write_text(text.replace("presence: M", "presence: O", 1))

    code, out, _ = program.run("spec", "changes", "--base-dir", str(EXAMPLE))

    assert code == 0
    assert "5 entries, 0 reviewed, 0 added, 0 removed, 1 changes of IEs." in out
    assert out.endswith(f"## {key}\n\n- `MME-UE-S1AP-ID`: presence M to O\n")
