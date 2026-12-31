"""Rules of the copy that leaves the server."""

import json
from collections.abc import Iterable
from pathlib import Path, PurePosixPath
from typing import Any

import pytest

from psim_core.model import EvidenceIndex
from psim_core.model.artifact_paths import (
    EVIDENCE_INDEX_PATH,
    PACK_FILE,
    get_published_pack_directory,
    get_spec_directory,
)
from psim_core.model.errors import (
    AccessDeniedError,
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.publication.usecases.export_packs_use_case import (
    ExportPacksUseCase,
)
from psim_core.test.evidence_stages import (
    CONTENT_REV,
    CUSTODIAN,
    REVIEWER,
    EvidenceStages,
    build_fake_stages,
    store_content,
)
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.pipeline_samples import PLAIN_MANIFEST

VARIANT = "4g/3a"
OTHER_REV = "c0ffee222222"
SPEC_KEY = "s1ap.UEContextReleaseRequest"


class FakePortableCopiesAdapter:
    """Keep the files, but only when all of them came."""

    def __init__(self) -> None:
        self.files: dict[str, bytes] = {}

    def write(self, files: Iterable[tuple[PurePosixPath, bytes]]) -> None:
        self.files = {str(path): data for path, data in files}

    def read(self, path: str) -> Any:
        return json.loads(self.files[path])


@pytest.fixture
def stages(tmp_path: Path) -> EvidenceStages:
    return build_fake_stages(tmp_path)


@pytest.fixture
def copies() -> FakePortableCopiesAdapter:
    return FakePortableCopiesAdapter()


@pytest.fixture
def export(
    stages: EvidenceStages, copies: FakePortableCopiesAdapter
) -> ExportPacksUseCase:
    return ExportPacksUseCase(
        stages.content, stages.artifacts, copies, stages.guard
    )


def _publish(stages: EvidenceStages, content_rev: str = CONTENT_REV) -> str:
    store_content(stages.artifacts, content_rev)
    instance_id = stages.prepare_pack(PLAIN_MANIFEST.manifest_id, content_rev)
    pack_id = stages.approve_pack(instance_id, content_rev=content_rev)
    return stages.publish_pack(pack_id).identifier


def _store_spec_entry(stages: EvidenceStages) -> None:
    entry = {
        "schema_version": 1,
        "spec_key": SPEC_KEY,
        "protocol": SPEC_KEY.partition(".")[0],
        "name": "UE CONTEXT RELEASE REQUEST",
        "release": "Rel-19",
        "source": {
            "doc": "TS 36.413",
            "version": "19.2.0",
            "clause": "9.1.4.5",
            "kind": "asn1",
        },
        "ies": [{"id": "cause", "name": "Cause", "presence": "M"}],
        "generated": {
            "tool_rev": "1",
            "at": "2026-12-30T00:00:00Z",
            "reviewed": False,
        },
    }
    index = {
        "schema_version": 1,
        "content_rev": CONTENT_REV,
        "entries": [
            {
                "spec_key": SPEC_KEY,
                "name": entry["name"],
                "path": f"{SPEC_KEY}.json",
                "reviewed": False,
            }
        ],
    }
    directory = get_spec_directory(CONTENT_REV)
    for name, document in ((f"{SPEC_KEY}.json", entry), ("index.json", index)):
        stages.artifacts.store(directory / name, json.dumps(document).encode())


def _mark_raw(stages: EvidenceStages, path: PurePosixPath) -> None:
    text = stages.artifacts.retrieve(path).decode()
    changed = text.replace('"pseudonymized"', '"raw"')
    assert changed != text
    stages.artifacts.store(path, changed.encode())


def test_given_published_pack_when_exported_then_copy_is_complete(
    stages: EvidenceStages,
    copies: FakePortableCopiesAdapter,
    export: ExportPacksUseCase,
) -> None:
    pack_id = _publish(stages)

    result = export.execute((), REVIEWER)

    assert (result.content_rev, result.pack_ids) == (CONTENT_REV, (pack_id,))
    assert copies.read("config.json") == {
        "static_root": "static/",
        "spec_details": "full",
    }
    root = PurePosixPath("publish")
    published = stages.artifacts.retrieve_directory(root)
    assert {
        path.removeprefix("static/"): data
        for path, data in copies.files.items()
        if path != "config.json"
    } == {
        path.relative_to(published).as_posix(): path.read_bytes()
        for path in published.rglob("*")
        if path.is_file()
    }


def test_given_no_spec_when_exported_then_entry_has_only_its_place(
    stages: EvidenceStages,
    copies: FakePortableCopiesAdapter,
    export: ExportPacksUseCase,
) -> None:
    _publish(stages)
    _store_spec_entry(stages)
    path = f"static/spec/{CONTENT_REV}/{SPEC_KEY}.json"
    export.execute((), REVIEWER)
    assert copies.read(path)["ies"][0]["name"] == "Cause"

    export.execute((), REVIEWER, has_spec_ies=False)

    entry = copies.read(path)
    assert entry["ies"] == []
    assert entry["name"] == "UE CONTEXT RELEASE REQUEST"
    assert entry["source"]["clause"] == "9.1.4.5"
    assert copies.read("config.json")["spec_details"] == "reference"


@pytest.mark.parametrize("is_index", [True, False])
def test_given_raw_pack_when_exported_then_refused(
    stages: EvidenceStages,
    copies: FakePortableCopiesAdapter,
    export: ExportPacksUseCase,
    *,
    is_index: bool,
) -> None:
    pack_id = _publish(stages)
    pack_file = get_published_pack_directory(pack_id) / PACK_FILE
    _mark_raw(stages, EVIDENCE_INDEX_PATH if is_index else pack_file)

    with pytest.raises(InputDataError, match="real values"):
        export.execute((), REVIEWER)

    assert copies.files == {}


def test_given_changed_message_when_exported_then_refused(
    stages: EvidenceStages,
    copies: FakePortableCopiesAdapter,
    export: ExportPacksUseCase,
) -> None:
    pack_id = _publish(stages)
    path = get_published_pack_directory(pack_id) / "messages" / "9.0.json"
    stages.artifacts.store(path, b"{}")

    with pytest.raises(ConflictError, match=pack_id):
        export.execute((), REVIEWER)

    assert copies.files == {}


def test_given_replaced_pack_when_exported_then_only_new_one_goes(
    stages: EvidenceStages,
    copies: FakePortableCopiesAdapter,
    export: ExportPacksUseCase,
) -> None:
    first = _publish(stages)
    second = _publish(stages, OTHER_REV)

    assert export.execute((), REVIEWER).pack_ids == (second,)

    index = EvidenceIndex.from_json(copies.files["static/evidence/index.json"])
    assert index.variants[VARIANT].default == second
    assert not any(first in path for path in copies.files)
    with pytest.raises(InputDataError, match="newer pack"):
        export.execute([first], REVIEWER)


def test_given_unknown_pack_when_exported_then_error(
    stages: EvidenceStages, export: ExportPacksUseCase
) -> None:
    with pytest.raises(NotFoundError, match="nothing is published"):
        export.execute((), REVIEWER)
    _publish(stages)
    with pytest.raises(NotFoundError, match="ep-000000000000-1"):
        export.execute(["ep-000000000000-1"], REVIEWER)


def test_given_role_when_exported_then_event_names_the_packs(
    stages: EvidenceStages,
    copies: FakePortableCopiesAdapter,
    export: ExportPacksUseCase,
) -> None:
    pack_id = _publish(stages)
    events = stages.events
    assert isinstance(events, FakeAuditEventsAdapter)
    events.events.clear()

    with pytest.raises(AccessDeniedError):
        export.execute((), CUSTODIAN)
    assert not copies.files
    export.execute((), REVIEWER, has_spec_ies=False)

    denied, done = (event.content for event in events.events)
    assert (denied["action"], denied["result"]) == ("export_packs", "denied")
    assert (done["actor"], done["object_id"]) == ("reviewer02", CONTENT_REV)
    assert done["details"] == {"packs": pack_id, "has_spec_ies": False}
