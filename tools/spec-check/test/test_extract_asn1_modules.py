import hashlib
import zipfile
from pathlib import Path

import pytest

from extract_asn1_modules import ExtractionError, run, select_asn1

_NAMESPACE = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _write_document(path: Path, paragraphs: list[str]) -> str:
    body = "".join(f"<w:p><w:r>{text}</w:r></w:p>" for text in paragraphs)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(
            "word/document.xml",
            f'<w:document xmlns:w="{_NAMESPACE}">{body}</w:document>',
        )
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_sources(directory: Path, files: dict[str, str]) -> list[str]:
    path = directory / "sources.yaml"
    path.write_text(
        "schema_version: 1\nbaseline_release: 19\nsources:\n"
        + "".join(
            "  - doc: TS 36.413\n"
            "    version: 19.2.0\n"
            f"    file: {name}\n"
            f"    sha256: '{sha256}'\n"
            "    fetched_on: '2026-12-29'\n"
            for name, sha256 in files.items()
        ),
        encoding="utf-8",
    )
    return ["--sources", str(path), "--spec-dir", str(directory)]


@pytest.fixture
def document(tmp_path: Path) -> Path:
    (tmp_path / "docs").mkdir()
    return tmp_path / "docs" / "36413.docx"


def test_given_document_when_run_then_only_marked_parts(
    tmp_path: Path, document: Path
) -> None:
    sha256 = _write_document(
        document,
        [
            "<w:t>Text of a clause</w:t>",
            "<w:t>-- /example/ ASN1START</w:t>",
            "<w:t>Example ::= NULL</w:t>",
            "<w:t>-- ASN1STOP</w:t>",
            "<w:t>-- ASN1START</w:t>",
            "<w:t>A</w:t><w:noBreakHyphen/><w:t>B</w:t><w:tab/>"
            "<w:t>::= NULL </w:t><w:br/><w:t>C ::=\u00a0NULL</w:t>",
            "<w:t>-- ASN1STOP</w:t>",
            "<w:t>-- ASN1START</w:t>",
            "<w:t>END</w:t>",
            "<w:t>-- ASN1STOP</w:t>",
        ],
    )
    args = _write_sources(
        tmp_path, {"docs/36413.docx": sha256, "asn1/36413.asn": "0" * 64}
    )

    assert run(args) == 0
    assert (tmp_path / "asn1" / "36413.asn").read_text(encoding="utf-8") == (
        "A-B\t::= NULL\nC ::= NULL\nEND\n"
    )


def test_given_other_document_when_run_then_no_module(
    tmp_path: Path, document: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_document(document, ["<w:t>-- ASN1START</w:t>"])
    args = _write_sources(
        tmp_path, {"docs/36413.docx": "0" * 64, "asn1/36413.asn": "0" * 64}
    )

    assert run(args) == 1
    assert "SHA-256 is" in capsys.readouterr().err
    assert not (tmp_path / "asn1").exists()


def test_given_module_without_document_when_run_then_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(_write_sources(tmp_path, {"asn1/36413.asn": "0" * 64})) == 1
    assert "docs/36413.docx is not in the list" in capsys.readouterr().err


@pytest.mark.parametrize(
    "lines",
    [
        pytest.param(["text"], id="no-part"),
        pytest.param(["-- ASN1START", "END"], id="no-stop"),
        pytest.param(["-- ASN1START", "-- ASN1START"], id="two-starts"),
    ],
)
def test_given_wrong_tags_when_select_then_error(lines: list[str]) -> None:
    with pytest.raises(ExtractionError):
        select_asn1(lines)
