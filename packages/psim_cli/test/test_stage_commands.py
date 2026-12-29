import sys
from pathlib import Path

import pytest
from typer.testing import CliRunner

from psim_adapters.input_files import read_input_file
from psim_cli.main import app, main
from psim_core.model import TopologyMap
from psim_core.model.errors import InputDataError
from psim_core.model.vocabulary import Stage
from psim_core.test.pipeline_samples import INPUTS, TOPOLOGY

CONTENT = Path(__file__).resolve().parents[3] / "content"


@pytest.mark.parametrize("stage", Stage)
def test_given_stage_when_help_asked_then_command_exists(stage: Stage) -> None:
    result = CliRunner().invoke(app, [stage.value, "--help"])

    assert result.exit_code == 0


@pytest.mark.parametrize("missing", ["PSIM_IMAGE", "PSIM_DATABASE_URL"])
def test_given_missing_setting_when_main_runs_then_one_line_and_code_1(
    missing: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    settings = {"PSIM_IMAGE": "dev", "PSIM_DATABASE_URL": "postgresql://x/y"}
    for name, value in settings.items():
        monkeypatch.setenv(name, value)
    monkeypatch.delenv(missing)
    monkeypatch.setattr(sys, "argv", _build_arguments(tmp_path))

    with pytest.raises(SystemExit) as caught:
        main()

    assert caught.value.code == 1
    assert capsys.readouterr().err == (
        f"psim: set the environment variable {missing}\n"
    )


def test_given_missing_option_when_run_then_code_2() -> None:
    assert CliRunner().invoke(app, ["decipher"]).exit_code == 2


def _build_arguments(directory: Path) -> list[str]:
    (directory / "inputs.json").write_bytes(INPUTS.to_json())
    (directory / "topology.yaml").write_bytes(TOPOLOGY.to_json())
    return [
        "psim",
        "decipher",
        f"--data-dir={directory / 'data'}",
        f"--inputs={directory / 'inputs.json'}",
        f"--topology={directory / 'topology.yaml'}",
        f"--content-dir={CONTENT}",
    ]


def test_given_inputs_and_rule_when_deciphered_then_code_2(
    tmp_path: Path,
) -> None:
    rule = "--decode-as=tcp.port==8080,http2"

    result = CliRunner().invoke(
        app,
        [*_build_arguments(tmp_path)[1:], "--created-by=custodian01", rule],
    )

    assert result.exit_code == 2
    # With colours, the name of an option is not one piece of text.
    assert "these rules" in result.stderr


@pytest.mark.parametrize("text", ["trace.pcapng", "=trace.pcapng", "core="])
def test_given_file_without_point_when_ingested_then_code_2(
    text: str, tmp_path: Path
) -> None:
    result = CliRunner().invoke(
        app,
        ["ingest", f"--data-dir={tmp_path}", "--trace-class=lab", text],
    )

    assert result.exit_code == 2
    assert "POINT=FILE" in result.stderr


@pytest.mark.parametrize(
    "text",
    ["core", "=1", "core=", "core=fast", "core=nan", "core=0.0000000001"],
)
def test_given_wrong_clock_offset_when_ingested_then_code_2(
    text: str, tmp_path: Path
) -> None:
    result = CliRunner().invoke(
        app,
        [
            "ingest",
            f"--data-dir={tmp_path}",
            "--trace-class=lab",
            f"--clock-offset={text}",
            "core=trace.pcap",
        ],
    )

    assert result.exit_code == 2
    assert "POINT=SECONDS" in result.stderr


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(b"nodes: [", id="not_yaml"),
        pytest.param(b"\xff\xfe\x00", id="not_text"),
        pytest.param(b"nodes: secret-value", id="wrong_contract"),
        pytest.param(b"a: 2026-12-25", id="date"),
        pytest.param(b"", id="empty"),
    ],
)
def test_given_wrong_file_when_read_then_refused_without_its_text(
    data: bytes, tmp_path: Path
) -> None:
    path = tmp_path / "topology.yaml"
    path.write_bytes(data)

    with pytest.raises(InputDataError) as caught:
        read_input_file(path, TopologyMap)

    assert "topology.yaml" in str(caught.value)
    assert "secret-value" not in str(caught.value)


def test_given_missing_file_when_read_then_refused(tmp_path: Path) -> None:
    with pytest.raises(InputDataError, match="cannot read"):
        read_input_file(tmp_path / "topology.yaml", TopologyMap)
