"""What the viewers see after a restoration."""

from pathlib import Path

import pytest

from psim_core.model import EvidenceIndex
from psim_core.model.artifact_paths import (
    CURRENT_FILE_PATH,
    EVIDENCE_INDEX_PATH,
    PACK_FILE,
    get_pack_directory,
    get_published_pack_directory,
    get_scenario_directory,
)
from psim_core.model.backup import SavedPublication
from psim_core.model.publication import CurrentPublication
from psim_core.model.vocabulary import PackStatus
from psim_core.publication.publication_pointers import PublicationPointers
from psim_core.publication.usecases.restore_publication_use_case import (
    RestorePublicationUseCase,
)
from psim_core.test.evidence_stages import (
    CONTENT_REV,
    EvidenceStages,
    build_fake_stages,
    store_content,
)
from psim_core.test.pipeline_samples import PLAIN_MANIFEST

VARIANT = "4g/3a"
NEW_REV = "c0ffee222222"


class Server:
    """A server with one published pack, and then its publish root is lost."""

    def __init__(self, directory: Path) -> None:
        self.stages: EvidenceStages = build_fake_stages(directory)
        instance = self.stages.prepare_pack(PLAIN_MANIFEST.manifest_id)
        self.pack_id = self.stages.approve_pack(instance)
        self.stages.publish_pack(self.pack_id, label="Lab")
        self.saved = SavedPublication(current=self.current, index=self.index)
        self.stages.artifacts.remove(get_published_pack_directory(self.pack_id))
        # The release that is installed now is a newer one.
        store_content(self.stages.artifacts, NEW_REV)
        self.stages.artifacts.remove(EVIDENCE_INDEX_PATH)
        PublicationPointers(self.stages.artifacts).move(
            EvidenceIndex.model_validate(
                {
                    "schema_version": 1,
                    "version": 1,
                    "variants": {"5g/3a": {"default": None, "packs": ()}},
                }
            ),
            NEW_REV,
        )

    @property
    def index(self) -> EvidenceIndex:
        return EvidenceIndex.from_json(
            self.stages.artifacts.retrieve(EVIDENCE_INDEX_PATH)
        )

    @property
    def current(self) -> CurrentPublication:
        return CurrentPublication.from_json(
            self.stages.artifacts.retrieve(CURRENT_FILE_PATH)
        )

    def restore(
        self, *, saved: SavedPublication | None = None
    ) -> tuple[str, ...]:
        return RestorePublicationUseCase(
            self.stages.entries, self.stages.artifacts
        ).execute(saved or self.saved)


@pytest.fixture
def server(tmp_path: Path) -> Server:
    return Server(tmp_path)


def test_given_backup_when_restored_then_same_packs_labels_and_content(
    server: Server,
) -> None:
    assert server.restore() == ()

    content = server.index.variants[VARIANT]
    assert content == server.saved.index.variants[VARIANT]
    assert (content.default, content.packs[0].label) == (server.pack_id, "Lab")
    assert "5g/3a" in server.index.variants
    assert server.current.content_rev == CONTENT_REV
    assert server.current.evidence_version == server.index.version
    published = get_published_pack_directory(server.pack_id)
    assert server.stages.artifacts.exists(published / PACK_FILE)
    before = server.index
    assert server.restore() == ()
    assert server.index == before


def test_given_no_build_of_content_when_restored_then_shown_after_copy(
    server: Server,
) -> None:
    server.stages.artifacts.remove(get_scenario_directory(CONTENT_REV))

    pack_fault, content_fault = server.restore()

    assert f"copy the build {CONTENT_REV}" in pack_fault
    assert f"the viewers see the content {NEW_REV}" in content_fault
    hidden = server.index
    assert hidden.variants[VARIANT].packs == ()
    assert server.current.content_rev == NEW_REV

    store_content(server.stages.artifacts, CONTENT_REV)
    assert server.restore() == ()
    # A browser with the older index must see that it changed.
    assert server.index.version > hidden.version
    assert server.index.variants[VARIANT].default == server.pack_id


def test_given_damaged_or_withdrawn_pack_when_restored_then_hidden(
    server: Server,
) -> None:
    artifacts, entries = server.stages.artifacts, server.stages.entries
    place = get_pack_directory(server.pack_id) / "bindings.json"
    good = artifacts.retrieve(place)
    artifacts.store(place, b"{}")
    (fault,) = server.restore()
    assert "do not have the hashes" in fault

    artifacts.store(place, good)
    entries.store_pack_status(server.pack_id, PackStatus.WITHDRAWN)
    (fault,) = server.restore()
    assert "it is withdrawn in the database" in fault
    published = get_published_pack_directory(server.pack_id)
    assert not artifacts.exists(published)


def test_given_pack_of_a_release_when_restored_then_only_with_its_files(
    server: Server,
) -> None:
    text = server.saved.index.to_json().replace(
        server.pack_id.encode(), b"ep-0123456789ab-1"
    )
    saved = server.saved.model_copy(
        update={"index": EvidenceIndex.from_json(text)}
    )

    release_fault, own_fault = server.restore(saved=saved)

    assert "nor in the content of this release" in release_fault
    assert f"{server.pack_id} is published in the database" in own_fault
    directory = get_published_pack_directory("ep-0123456789ab-1")
    server.stages.artifacts.store(directory / PACK_FILE, b"{}")
    assert server.restore(saved=saved) == (own_fault,)


def test_given_no_publication_in_backup_when_restored_then_pack_named(
    server: Server,
) -> None:
    before = server.index

    (fault,) = RestorePublicationUseCase(
        server.stages.entries, server.stages.artifacts
    ).execute(None)

    assert "publish or withdraw it" in fault
    assert server.index == before
