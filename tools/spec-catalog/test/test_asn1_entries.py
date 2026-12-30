import hashlib
import zipfile
from pathlib import Path

import pytest

import asn1_entries
from asn1_modules import CompilationError, compile_modules
from psim_core.model.errors import NotFoundError
from psim_core.model.spec_entry import SpecEntry, SpecIE
from psim_core.model.spec_generation import ASN1Document, DifferenceKind
from psim_core.model.spec_sources import SpecSources
from spec_store import SpecStore

WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

# A small module with the forms that the 3GPP modules use.
MODULES = """
Sample-Contents DEFINITIONS AUTOMATIC TAGS ::= BEGIN

ProtocolIE-ID ::= INTEGER (0..65535)
Criticality ::= ENUMERATED { reject, ignore, notify }
Presence ::= ENUMERATED { optional, conditional, mandatory }

SAMPLE-IES ::= CLASS {
  &id ProtocolIE-ID UNIQUE,
  &criticality Criticality,
  &Value,
  &presence Presence
} WITH SYNTAX {
  ID &id CRITICALITY &criticality TYPE &Value PRESENCE &presence
}

Field {SAMPLE-IES : Set} ::= SEQUENCE {
  id SAMPLE-IES.&id ({Set}),
  criticality SAMPLE-IES.&criticality ({Set}{@id}),
  value SAMPLE-IES.&Value ({Set}{@id})
}
Container {SAMPLE-IES : Set} ::= SEQUENCE (SIZE (0..9)) OF Field {{Set}}

id-Node-ID ProtocolIE-ID ::= 1
id-Reason ProtocolIE-ID ::= 2
id-ItemList ProtocolIE-ID ::= 3
id-Late ProtocolIE-ID ::= 4
id-Other ProtocolIE-ID ::= 5

SampleRequest ::= SEQUENCE {
  parts Container {{SampleRequest-IEs}},
  ...
}
SampleRequest-IEs SAMPLE-IES ::= {
  { ID id-Node-ID CRITICALITY reject TYPE Node-ID PRESENCE mandatory } |
  { ID id-Reason CRITICALITY ignore TYPE Reason PRESENCE conditional } |
  { ID id-ItemList CRITICALITY ignore TYPE ItemList PRESENCE optional },
  ...
}
Node-ID ::= INTEGER (0..255)
Reason ::= CHOICE {
  radio INTEGER,
  spare1 NULL,
  extension Field {{ReasonExtensions}}
}
ReasonExtensions SAMPLE-IES ::= {
  { ID id-Late CRITICALITY ignore TYPE Node-ID PRESENCE mandatory } |
  { ID id-Other CRITICALITY ignore TYPE Node-ID PRESENCE mandatory },
  ...
}
ItemList ::= SEQUENCE (SIZE (1..4)) OF Item
Item ::= SEQUENCE {
  number INTEGER,
  inner OCTET STRING (CONTAINING Inner) OPTIONAL,
  emptyExtensions Container {{NoExtensions}} OPTIONAL
}
NoExtensions SAMPLE-IES ::= { ... }
Inner ::= SEQUENCE { first Deep, second BOOLEAN DEFAULT FALSE }
Deep ::= SEQUENCE { below Deeper }
Deeper ::= SEQUENCE { last BOOLEAN }

Sample-Tree ::= SEQUENCE {
  extensions CHOICE { known Item, future SEQUENCE {} }
}

END
"""


def _write_word_file(path: Path) -> None:
    def paragraph(style: str, number: str, text: str) -> str:
        return (
            f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr>'
            f"<w:r><w:t>{number}</w:t><w:tab/><w:t>{text}</w:t></w:r></w:p>"
        )

    body = (
        paragraph("Heading3", "9.1.1", "SAMPLE REQUEST")
        + "<w:p><w:r><w:t>Direction: A </w:t><w:sym/><w:t> B</w:t></w:r></w:p>"
        + paragraph("Heading3", "9.2.1", "Node ID")
        + paragraph("Heading3", "9.2.2", "Reason")
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(
            "word/document.xml",
            f'<w:document xmlns:w="{WORD}">{body}</w:document>',
        )


def _document(**changes: object) -> ASN1Document:
    return ASN1Document.from_document(
        {
            "doc": "TS 99.001",
            "file": "sample.asn",
            "text": "sample.docx",
            "protocol": "sample",
            "module": "Sample-Contents",
            "codes": "Sample-Contents",
            "reference": "Sample",
            "message_clause": "9.1",
            "ie_clause": "9.2",
            "messages": ["SampleRequest"],
        }
        | changes
    )


@pytest.fixture
def store(tmp_path: Path) -> SpecStore:
    (tmp_path / "sample.asn").write_text(MODULES, encoding="utf-8")
    _write_word_file(tmp_path / "sample.docx")
    sources = [
        {
            "doc": "TS 99.001",
            "version": "19.1.0",
            "file": name,
            "sha256": hashlib.sha256(
                (tmp_path / name).read_bytes()
            ).hexdigest(),
            "fetched_on": "2026-12-29",
        }
        for name in ("sample.asn", "sample.docx")
    ]
    return SpecStore(
        SpecSources.from_document(
            {"schema_version": 1, "baseline_release": 19, "sources": sources}
        ),
        tmp_path,
    )


@pytest.fixture(autouse=True)
def _reference(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Use older modules without one IE as the second source."""
    old = tmp_path / "old.asn"
    line = (
        " |\n  { ID id-ItemList CRITICALITY ignore TYPE ItemList "
        "PRESENCE optional }"
    )
    assert line in MODULES
    old.write_text(MODULES.replace(line, ""), encoding="utf-8")
    monkeypatch.setattr(
        asn1_entries, "load_reference", lambda _: compile_modules(old)
    )


def _generate(store: SpecStore, **changes: object) -> SpecEntry:
    result = asn1_entries.generate_document(_document(**changes), store)
    return result.entries[0]


def _find(ies: tuple[SpecIE, ...], *path: str) -> SpecIE:
    ie = next(ie for ie in ies if ie.id == path[0])
    return _find(ie.children, *path[1:]) if path[1:] else ie


def test_given_list_of_ies_when_generated_then_codes_and_clauses(
    store: SpecStore,
) -> None:
    entry = _generate(store)

    assert entry.spec_key == "sample.SampleRequest"
    assert entry.name == "SAMPLE REQUEST"
    assert entry.direction == "A to B"
    assert entry.source.clause == "9.1.1"
    assert not entry.generated.reviewed
    node = entry.ies[0]
    assert (node.id, node.name, node.presence) == ("Node-ID", "Node ID", "M")
    assert (node.type, node.ref) == ("Node-ID", "9.2.1")
    assert node.attrs is not None
    assert (node.attrs.ie_id, node.attrs.criticality) == (1, "reject")
    assert [ie.presence for ie in entry.ies] == ["M", "C", "O"]


def test_given_choice_when_generated_then_each_part_is_conditional(
    store: SpecStore,
) -> None:
    reason = _find(_generate(store).ies, "Reason")

    assert [ie.id for ie in reason.children] == ["radio", "extension"]
    assert {ie.presence for ie in reason.children} == {"C"}
    assert reason.children[0].condition == "CHOICE in Reason"
    late = _find(reason.children, "extension", "Late")
    assert (late.presence, late.condition) == ("C", "one IE of extension")


def test_given_list_when_generated_then_item_without_empty_parts(
    store: SpecStore,
) -> None:
    item = _find(_generate(store).ies, "ItemList", "Item")

    assert [ie.id for ie in item.children] == ["number", "inner"]
    inner = item.children[1]
    assert (inner.type, inner.presence) == ("OCTET STRING", "O")
    assert inner.attrs is not None
    assert inner.attrs.model_dump()["contains"] == "Inner"
    assert [ie.presence for ie in inner.children] == ["M", "O"]


def test_given_deep_type_when_generated_then_three_levels(
    store: SpecStore,
) -> None:
    deep = _find(_generate(store).ies, "ItemList", "Item", "inner", "first")

    assert deep.type == "Deep"
    assert deep.children == ()


def test_given_tree_when_generated_then_no_codes_and_no_empty_choice(
    store: SpecStore,
) -> None:
    changes = {"messages": ["Sample-Tree"], "codes": "Sample-Contents"}
    entry = _generate(store, **changes)

    assert entry.spec_key == "sample.SampleTree"
    known = _find(entry.ies, "extensions", "known")
    assert known.attrs is None
    assert [ie.id for ie in entry.ies[0].children] == ["known"]


def test_given_container_when_generated_then_protocol_inside(
    store: SpecStore,
) -> None:
    entry = _generate(store, containers={"Reason": "other"})

    attrs = _find(entry.ies, "Reason").attrs

    assert attrs is not None
    assert attrs.model_dump()["contains"] == "other"
    assert attrs.ie_id is not None


def test_given_older_reference_when_generated_then_difference(
    store: SpecStore,
) -> None:
    result = asn1_entries.generate_document(_document(), store)

    assert [(item.ie, item.kind) for item in result.differences] == [
        ("ItemList", DifferenceKind.ADDED)
    ]


def test_given_unknown_message_when_generated_then_error(
    store: SpecStore,
) -> None:
    with pytest.raises(NotFoundError, match="has no Absent"):
        _generate(store, messages=["Absent"])


def test_given_text_that_is_not_asn1_when_compiled_then_error(
    tmp_path: Path,
) -> None:
    path = tmp_path / "bad.asn"
    path.write_text("X DEFINITIONS ::= BEGIN A ::= Absent END")

    with pytest.raises(CompilationError, match=r"bad\.asn"):
        compile_modules(path)
