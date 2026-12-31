from collections.abc import Iterable, Iterator
from pathlib import Path

import pytest

from psim_core.decoding.spec_matcher import SpecMatcher
from psim_core.decoding.usecases.run_detail_pass_use_case import (
    RunDetailPassUseCase,
)
from psim_core.model import DecodeManifest, MessageDetail
from psim_core.model.artifact_paths import get_message_detail_path
from psim_core.model.errors import NotFoundError, ToolError
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_match_rules import CodeMatching, CodePart
from psim_core.test.catalog_entries_contract import (
    INSTANCE,
    INSTANCE_ID,
    store_instance,
)
from psim_core.test.catalog_samples import (
    MANIFEST_ID,
    TRACE_ID,
    build_binding,
)
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_message_details_adapter import (
    FakeMessageDetailsAdapter,
)
from psim_core.test.fake_spec_entries_adapter import FakeSpecEntriesAdapter
from psim_core.test.sad_contract import load_json_example


def _build(
    decoder: FakeMessageDetailsAdapter,
    entries: FakeCatalogEntriesAdapter,
    artifacts: FakeArtifactsAdapter,
    spec_entries: FakeSpecEntriesAdapter | None = None,
) -> RunDetailPassUseCase:
    matcher = SpecMatcher(spec_entries or FakeSpecEntriesAdapter())
    return RunDetailPassUseCase(decoder, entries, artifacts, matcher)


class _BrokenDecoder(FakeMessageDetailsAdapter):
    def decode(
        self, manifest: DecodeManifest, keys: Iterable[str]
    ) -> Iterator[MessageDetail]:
        yield from super().decode(manifest, list(keys)[:1])
        raise ToolError("the decoder stopped")


class _NestedDecoder(FakeMessageDetailsAdapter):
    """Put 99.1 in 99.0, and 99.0 in 98.0."""

    def decode(
        self, manifest: DecodeManifest, keys: Iterable[str]
    ) -> Iterator[MessageDetail]:
        parents = {"99.1": "99.0", "99.0": "98.0"}
        for detail in super().decode(manifest, keys):
            yield detail.model_copy(update={"parent": parents.get(detail.key)})


@pytest.fixture
def entries() -> FakeCatalogEntriesAdapter:
    entries = FakeCatalogEntriesAdapter()
    store_instance(entries)
    entries.store_bindings(
        [
            build_binding(INSTANCE, "4g/1a/main/s1", ("1540.0", "99.1")),
            build_binding(INSTANCE, "4g/1a/main/s2", ("1540.0",)),
        ]
    )
    return entries


@pytest.fixture
def artifacts(tmp_path: Path) -> FakeArtifactsAdapter:
    return FakeArtifactsAdapter(tmp_path)


def test_given_bound_messages_when_run_then_each_detail_is_stored_once(
    entries: FakeCatalogEntriesAdapter, artifacts: FakeArtifactsAdapter
) -> None:
    decoder = FakeMessageDetailsAdapter()

    count = _build(decoder, entries, artifacts).execute(INSTANCE_ID)

    assert count == 2
    assert decoder.calls == [(MANIFEST_ID, ["99.1", "1540.0"])]
    path = get_message_detail_path(TRACE_ID, MANIFEST_ID, "1540.0")
    assert MessageDetail.from_json(artifacts.retrieve(path)).key == "1540.0"


def test_given_stored_details_when_run_again_then_only_new_keys_are_decoded(
    entries: FakeCatalogEntriesAdapter, artifacts: FakeArtifactsAdapter
) -> None:
    decoder = FakeMessageDetailsAdapter()
    use_case = _build(decoder, entries, artifacts)
    use_case.execute(INSTANCE_ID)

    assert use_case.execute(INSTANCE_ID) == 0
    entries.store_bindings(
        [build_binding(INSTANCE, "4g/1a/main/s2", ("1550.0",))]
    )
    assert use_case.execute(INSTANCE_ID) == 1
    assert [keys for _, keys in decoder.calls] == [
        ["99.1", "1540.0"],
        ["1550.0"],
    ]


def test_given_decoder_that_fails_when_run_then_finished_details_stay(
    entries: FakeCatalogEntriesAdapter, artifacts: FakeArtifactsAdapter
) -> None:
    use_case = _build(_BrokenDecoder(), entries, artifacts)

    with pytest.raises(ToolError):
        use_case.execute(INSTANCE_ID)

    assert artifacts.exists(
        get_message_detail_path(TRACE_ID, MANIFEST_ID, "99.1")
    )


def test_given_unknown_instance_when_run_then_not_found(
    artifacts: FakeArtifactsAdapter,
) -> None:
    use_case = _build(
        FakeMessageDetailsAdapter(), FakeCatalogEntriesAdapter(), artifacts
    )

    with pytest.raises(NotFoundError):
        use_case.execute(INSTANCE_ID)


def test_given_nested_message_when_run_then_messages_around_it_too(
    entries: FakeCatalogEntriesAdapter, artifacts: FakeArtifactsAdapter
) -> None:
    decoder = _NestedDecoder()
    use_case = _build(decoder, entries, artifacts)

    assert use_case.execute(INSTANCE_ID) == 4

    assert [keys for _, keys in decoder.calls] == [
        ["99.1", "1540.0"],
        ["99.0"],
        ["98.0"],
    ]
    assert use_case.execute(INSTANCE_ID) == 0


def test_given_new_catalog_when_run_again_then_only_the_ies_change(
    entries: FakeCatalogEntriesAdapter, artifacts: FakeArtifactsAdapter
) -> None:
    decoder = FakeMessageDetailsAdapter()
    path = get_message_detail_path(TRACE_ID, MANIFEST_ID, "1540.0")
    _build(decoder, entries, artifacts).execute(INSTANCE_ID)
    before = MessageDetail.from_json(artifacts.retrieve(path))
    entry = SpecEntry.from_document(load_json_example("Z02", "spec_key"))
    rule = CodeMatching(
        method="code",
        code=(CodePart(attr="avp_code", field="none"),),
        name_prefix="s1ap.",
    )
    spec_entries = FakeSpecEntriesAdapter({entry.protocol: rule}, (entry,))

    count = _build(decoder, entries, artifacts, spec_entries).execute(
        INSTANCE_ID
    )

    after = MessageDetail.from_json(artifacts.retrieve(path))
    assert (count, len(decoder.calls)) == (0, 1)
    assert after.tree != before.tree
    assert after.model_copy(update={"tree": before.tree}) == before
