import shutil
from pathlib import Path

import pytest

from psim_adapters.filesystem.filesystem_spec_entries_adapter import (
    FilesystemSpecEntriesAdapter,
)
from psim_core.model.errors import InputDataError

CONTENT = Path(__file__).resolve().parents[3] / "content"
OVERRIDDEN = "s1ap.UEContextReleaseCommand"


@pytest.fixture
def content_dir(tmp_path: Path) -> Path:
    """Copy only one generated entry and its override."""
    for part in ("generated", "overrides"):
        name = f"spec-catalog/{part}/{OVERRIDDEN}.yaml"
        (tmp_path / name).parent.mkdir(parents=True)
        shutil.copy(CONTENT / name, tmp_path / name)
    return tmp_path


def test_given_content_when_rules_read_then_each_entry_has_a_rule() -> None:
    protocols = set(
        FilesystemSpecEntriesAdapter(CONTENT).retrieve_rules().protocols
    )

    assert protocols == {
        "diameter",
        "gtpv2",
        "nas-5gs",
        "nas-eps",
        "ngap",
        "pfcp",
        "s1ap",
        "sbi",
    }


def test_given_override_when_entry_read_then_additions_are_in_it(
    content_dir: Path,
) -> None:
    adapter = FilesystemSpecEntriesAdapter(content_dir)

    (entry,) = adapter.retrieve_entries(OVERRIDDEN)

    assert entry.spec_key == OVERRIDDEN
    assert any(ie.field_hints for ie in entry.ies)
    assert adapter.retrieve_entries(OVERRIDDEN)[0] is entry


def test_given_type_with_two_forms_when_read_then_both_forms() -> None:
    adapter = FilesystemSpecEntriesAdapter(CONTENT)

    assert [
        entry.spec_key
        for entry in adapter.retrieve_entries("nas-eps.DetachRequest")
    ] == [
        "nas-eps.DetachRequest.UEOriginating",
        "nas-eps.DetachRequest.UETerminated",
    ]
    assert adapter.retrieve_entries("nas-eps.NoSuchMessage") == ()


def test_given_entry_of_a_person_when_read_then_found() -> None:
    adapter = FilesystemSpecEntriesAdapter(CONTENT)

    assert len(adapter.retrieve_entries("gtp.EndMarker")) == 1


def test_given_override_that_does_not_fit_when_read_then_error(
    content_dir: Path,
) -> None:
    path = content_dir / f"spec-catalog/overrides/{OVERRIDDEN}.yaml"
    path.write_text(
        "schema_version: 1\n"
        f"spec_key: {OVERRIDDEN}\n"
        "ies: [{ie: No-Such-IE, field_hints: [s1ap.id]}]\n",
        encoding="utf-8",
    )

    with pytest.raises(InputDataError, match="does not fit"):
        FilesystemSpecEntriesAdapter(content_dir).retrieve_entries(OVERRIDDEN)


def test_given_no_rules_when_read_then_error(content_dir: Path) -> None:
    with pytest.raises(InputDataError):
        FilesystemSpecEntriesAdapter(content_dir).retrieve_rules()
