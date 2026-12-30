import json
from pathlib import Path

import pytest

from entry_file import format_entry
from generate_spec_entries import list_unexplained, write_files
from generation import compare_entries
from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    FilesystemContentSourcesAdapter,
    parse_content,
)
from psim_core.authoring.content_set import load_content
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_generation import DifferenceKind, SpecDifference

CONTENT = Path(__file__).resolve().parents[3] / "content"


def _entry(**changes: object) -> SpecEntry:
    ie = {
        "id": "Reason",
        "name": "Reason: why",
        "presence": "M",
        "type": "Reason",
        "ref": "9.2",
        "attrs": {"ie_id": 2},
        "children": [{"id": "radio", "name": "radio", "presence": "C"}],
    }
    return SpecEntry.from_document(
        {
            "schema_version": 1,
            "spec_key": "sample.Request",
            "protocol": "sample",
            "name": "REQUEST",
            "release": "Rel-19",
            "source": {
                "doc": "TS 99.001",
                "version": "19.1.0",
                "clause": "9.1",
                "kind": "asn1",
            },
            "ies": [ie | changes],
            "generated": {
                "tool_rev": "test",
                "at": "2026-12-29T00:00:00Z",
                "reviewed": False,
            },
        }
    )


def test_given_entry_when_written_and_read_then_same() -> None:
    entry = _entry()

    document, _ = parse_content(format_entry(entry))

    assert SpecEntry.from_document(document) == entry


@pytest.mark.parametrize(
    ("changes", "place", "kind"),
    [
        ({"presence": "O"}, "Reason", DifferenceKind.PRESENCE),
        ({"type": "Other"}, "Reason", DifferenceKind.TYPE),
        ({"attrs": {"ie_id": 3}}, "Reason", DifferenceKind.CODE),
        ({"children": []}, "Reason/radio", DifferenceKind.REMOVED),
    ],
)
def test_given_other_ie_when_compared_then_difference(
    changes: dict[str, object], place: str, kind: DifferenceKind
) -> None:
    found = compare_entries(_entry(**changes), _entry().ies)

    assert [(item.ie, item.kind) for item in found] == [(place, kind)]


def test_given_no_reference_when_compared_then_message_is_added() -> None:
    found = compare_entries(_entry(), None)

    assert [(item.ie, item.kind) for item in found] == [
        ("", DifferenceKind.ADDED)
    ]


def test_given_reasons_when_compared_then_both_sides_are_reported() -> None:
    new, old = (
        SpecDifference(spec_key="sample.A", ie=ie, kind=DifferenceKind.ADDED)
        for ie in ("New", "Old")
    )

    errors = list_unexplained([new], [old])

    assert errors[0].startswith("no reason for a difference")
    assert '"New"' in errors[0]
    assert errors[1].startswith("the difference is not there")
    assert list_unexplained([new], [new]) == []


def test_given_old_file_when_written_then_only_new_files(
    tmp_path: Path,
) -> None:
    (tmp_path / "old.yaml").write_bytes(b"old")
    (tmp_path / "same.yaml").write_bytes(b"same")

    changes = write_files(tmp_path, {"same.yaml": b"same", "new.yaml": b"n"})

    assert changes == ["removed old.yaml", "added new.yaml"]
    assert {path.name for path in tmp_path.iterdir()} == {
        "new.yaml",
        "same.yaml",
    }


def test_given_real_content_when_read_then_adapter_messages_have_entries() -> (
    None
):
    """Each message of an adapter whose spec we read has an entry."""
    content, issues = load_content(FilesystemContentSourcesAdapter(CONTENT))
    entries = content.map_spec_entries()
    generated = {
        entry.protocol
        for entry in entries.values()
        if entry.source.kind in {"asn1", "openapi"}
    }
    # A single IE in the body of the SBI is not a message.
    types = {
        name
        for name in content.list_message_types()
        if name.split(".")[0] in generated
        and not name.endswith((".InformationElement", ".unknown"))
    }

    assert issues == []
    assert types
    assert types - entries.keys() == set(), json.dumps(sorted(entries))
