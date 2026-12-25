from pathlib import Path

import pytest

from check_core_vocabulary import list_vocabulary_errors, run


@pytest.mark.parametrize(
    "line",
    [
        pytest.param('KEY = "gtpv2.message_type"', id="gtpv2_field"),
        pytest.param('KEY = "nas-eps.seq_no"', id="nas_field"),
        pytest.param('KEY = "sctp.data_tsn"', id="transport_field"),
        pytest.param("if protocol == 'ngap':", id="protocol_name"),
    ],
)
def test_given_protocol_word_when_checked_then_line_reported(
    line: str,
) -> None:
    errors = list_vocabulary_errors("core.py", f"\n{line}\n")

    assert errors == [
        f"core.py:2: a protocol or field name belongs in content/: {line}"
    ]


@pytest.mark.parametrize(
    "line",
    [
        pytest.param("class ForDecipheringNASMessages:", id="port_name"),
        pytest.param('KEY = "mme_ue_s1ap_id"', id="identifier_kind"),
        pytest.param('SCTP = "sctp"', id="transport_value"),
    ],
)
def test_given_name_of_model_when_checked_then_no_error(line: str) -> None:
    assert list_vocabulary_errors("core.py", line) == []


def test_given_field_in_module_when_run_then_exit_code_is_one(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "bad.py").write_text('KEY = "pfcp.seid"\n', encoding="utf-8")

    assert run([str(tmp_path)]) == 1
    assert "bad.py:1:" in capsys.readouterr().err


def test_given_clean_module_when_run_then_exit_code_is_zero(
    tmp_path: Path,
) -> None:
    (tmp_path / "good.py").write_text("COUNT = 1\n", encoding="utf-8")

    assert run([str(tmp_path)]) == 0


def test_given_no_module_when_run_then_exit_code_is_one(
    tmp_path: Path,
) -> None:
    assert run([str(tmp_path)]) == 1
