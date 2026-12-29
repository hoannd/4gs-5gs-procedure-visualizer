import zipfile
from pathlib import Path

import pytest

from word_tables import Cell, Heading, Table, create_ie_id, iterate_blocks

WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
STYLES = f"""<w:styles xmlns:w="{WORD}">
  <w:style w:styleId="H3"><w:name w:val="heading 3"/></w:style>
  <w:style w:styleId="Body"><w:name w:val="Normal"/></w:style>
</w:styles>"""


def _paragraph(content: str, style: str = "Body") -> str:
    return (
        f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr>'
        f"<w:r>{content}</w:r></w:p>"
    )


def _write_document(path: Path, body: str) -> Path:
    document = (
        f'<w:document xmlns:w="{WORD}"><w:body>{body}</w:body></w:document>'
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/styles.xml", STYLES)
        archive.writestr("word/document.xml", document)
    return path


def test_given_word_file_when_read_then_blocks_in_order(tmp_path: Path) -> None:
    body = (
        _paragraph("<w:t>8.2.1</w:t><w:tab/><w:t>Sample</w:t>", "H3")
        + _paragraph("<w:t>Text</w:t><w:noBreakHyphen/><w:t>end</w:t>")
        + "<w:tbl><w:tr>"
        + '<w:tc><w:tcPr><w:vMerge w:val="restart"/></w:tcPr>'
        + f"{_paragraph('<w:t>A</w:t>')}{_paragraph('<w:t>B</w:t>')}</w:tc>"
        + f"<w:tc><w:tcPr><w:vMerge/></w:tcPr>{_paragraph('')}</w:tc>"
        + "</w:tr></w:tbl>"
    )
    path = _write_document(tmp_path / "sample.docx", body)

    blocks = list(iterate_blocks(path))

    assert blocks == [
        Heading("8.2.1", "Sample", 3),
        "Text-end",
        Table(((Cell(("A", "B")), Cell((), is_continued=True)),)),
    ]


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("S103 PDN Data Forwarding Info", "S103-PDN-Data-Forwarding-Info"),
        ("5G-GUTI (new)", "5G-GUTI-new"),
        ("SGW's node", "SGWs-node"),
        ("SGW\N{RIGHT SINGLE QUOTATION MARK}s node", "SGWs-node"),
    ],
)
def test_given_name_when_id_made_then_words_with_hyphens(
    name: str, expected: str
) -> None:
    assert create_ie_id(name) == expected
