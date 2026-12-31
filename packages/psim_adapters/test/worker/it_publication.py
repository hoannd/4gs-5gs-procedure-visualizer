"""Stop each change of the publish root at each of its steps.

The files and the catalog are real. After each stop, the test reads the
publish root as the web application does.
"""

import os
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path, PurePosixPath
from typing import Any, Final

import pytest

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.test.database.temporary_database import create_database
from psim_core.model import EvidenceIndex, EvidencePack
from psim_core.model.publication import CurrentPublication
from psim_core.model.scenario import BuiltVariant, ScenarioIndex
from psim_core.model.spec_entry import SpecIndex
from psim_core.model.vocabulary import PackStatus
from psim_core.publication.pack_builder import check_pack_files
from psim_core.test.evidence_stages import (
    ADMIN,
    CONTENT_REV,
    CUSTODIAN,
    REVIEWER,
    EvidenceStages,
    build_approval,
    build_fake_stages,
    store_content,
)
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST

pytestmark = pytest.mark.integration

VARIANT: Final = "4g/3a"
OTHER_REV: Final = "c0ffee222222"
# More than any change has, so that a mistake does not run for ever.
STEPS_MAX: Final = 40

# The active content, the default pack, and the status of each pack.
type View = tuple[str, str | None, Mapping[str, str | None]]


class StoppedError(Exception):
    """The program stops here."""


class Stopper:
    """Count the steps that change a file or the catalog, and stop at one."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self._left: int | None = None
        for owner, name in (
            (Path, "rename"),
            (Path, "replace"),
            (PostgresCatalogEntriesAdapter, "store_bindings"),
            (PostgresCatalogEntriesAdapter, "store_review"),
            (PostgresCatalogEntriesAdapter, "store_pack"),
            (PostgresCatalogEntriesAdapter, "store_pack_status"),
        ):
            monkeypatch.setattr(owner, name, self._wrap(getattr(owner, name)))

    def _wrap(self, method: Callable[..., Any]) -> Callable[..., Any]:
        def run(*args: Any, **options: Any) -> Any:
            if self._left == 0:
                raise StoppedError
            if self._left is not None:
                self._left -= 1
            return method(*args, **options)

        return run

    def run(self, change: Callable[[], object], steps: int) -> bool:
        """Do a number of steps. Return True when that was the whole change."""
        self._left = steps
        try:
            change()
        except StoppedError:
            return False
        finally:
            self._left = None
        return True


@pytest.fixture
def databases() -> Iterator[Callable[[], str]]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-component`")
    opened = []

    def create() -> str:
        source = iter(create_database(server_url))
        opened.append(source)
        url = next(source)
        migrate_database(url)
        return url

    yield create
    for source in opened:
        next(source, None)


@pytest.fixture
def build_stages(
    tmp_path: Path, databases: Callable[[], str]
) -> Iterator[Callable[[int], tuple[Path, EvidenceStages]]]:
    engines = []

    def build(number: int) -> tuple[Path, EvidenceStages]:
        data = tmp_path / str(number)
        engine = build_engine(databases())
        engines.append(engine)
        stages = build_fake_stages(
            data,
            FilesystemArtifactsAdapter(data),
            PostgresCatalogEntriesAdapter(engine),
        )
        stages.content = FilesystemContentAdapter(data)
        store_content(stages.artifacts, OTHER_REV)
        return data, stages

    yield build
    for engine in engines:
        engine.dispose()


def _view(data: Path) -> View:
    """Read all that a viewer can reach, and check that it is complete."""
    root = data / "publish"
    current = CurrentPublication.from_json((root / "current.json").read_bytes())
    revision = current.content_rev
    scenarios = root / "scenario" / revision
    index = ScenarioIndex.from_json((scenarios / "index.json").read_bytes())
    for item in index.variants:
        BuiltVariant.from_json((scenarios / item.path).read_bytes())
    SpecIndex.from_json((root / "spec" / revision / "index.json").read_bytes())
    evidence = EvidenceIndex.from_json(
        (root / "evidence" / "index.json").read_bytes()
    )
    packs = evidence.variants[VARIANT]
    for pack in packs.packs:
        place = root / "evidence" / pack.pack_id
        summary = EvidencePack.from_json((place / "pack.json").read_bytes())
        check_pack_files(
            summary,
            {
                PurePosixPath(path.relative_to(place)): path.read_bytes()
                for path in place.rglob("*")
                if path.is_file() and path.name != "pack.json"
            },
        )
    statuses = {item.pack_id: item.status for item in packs.packs}
    assert packs.default is None or packs.default in statuses
    return revision, packs.default, statuses


def _publish(stages: EvidenceStages, content_rev: str) -> str:
    instance_id = stages.prepare_pack(PLAIN_MANIFEST.manifest_id, content_rev)
    pack_id = stages.approve_pack(instance_id, content_rev=content_rev)
    return stages.publish_pack(pack_id).identifier


def _publish_first(stages: EvidenceStages) -> Callable[[], object]:
    _publish(stages, CONTENT_REV)
    instance_id = stages.prepare_pack(PLAIN_MANIFEST.manifest_id, OTHER_REV)
    pack_id = stages.approve_pack(instance_id, content_rev=OTHER_REV)
    return lambda: stages.publish_pack(pack_id)


def _approve_first(stages: EvidenceStages) -> Callable[[], object]:
    _publish(stages, CONTENT_REV)
    instance_id = stages.prepare_pack(PLAIN_MANIFEST.manifest_id, OTHER_REV)
    stages.submit.execute(instance_id, OTHER_REV, CUSTODIAN)
    request = build_approval(instance_id, content_rev=OTHER_REV)

    def change() -> None:
        pack_id = stages.approve.execute(request, REVIEWER).identifier
        stages.publish_pack(pack_id)

    return change


def _publish_both(stages: EvidenceStages) -> Callable[[], object]:
    _publish(stages, CONTENT_REV)
    pack_id = _publish(stages, OTHER_REV)
    return lambda: stages.withdraw_pack(pack_id)


def _publish_one(stages: EvidenceStages) -> Callable[[], object]:
    _publish(stages, CONTENT_REV)
    return lambda: stages.activate.execute(OTHER_REV, ADMIN)


@pytest.mark.parametrize(
    ("prepare", "steps_min", "statuses"),
    [
        (_approve_first, 8, [PackStatus.SUPERSEDED, PackStatus.PUBLISHED]),
        (_publish_first, 5, [PackStatus.SUPERSEDED, PackStatus.PUBLISHED]),
        (_publish_both, 6, [PackStatus.PUBLISHED, PackStatus.WITHDRAWN]),
        (_publish_one, 1, [PackStatus.PUBLISHED]),
    ],
    ids=["approve", "publish", "withdraw", "activate"],
)
def test_given_change_when_stopped_at_any_step_then_viewers_see_full_files(
    build_stages: Callable[[int], tuple[Path, EvidenceStages]],
    monkeypatch: pytest.MonkeyPatch,
    prepare: Callable[[EvidenceStages], Callable[[], object]],
    steps_min: int,
    statuses: list[PackStatus],
) -> None:
    stopper = Stopper(monkeypatch)
    data, stages = build_stages(STEPS_MAX)
    change = prepare(stages)
    before = _view(data)
    change()
    after = _view(data)
    assert after != before

    steps, is_complete = 0, False
    while not is_complete:
        assert steps < STEPS_MAX
        data, stages = build_stages(steps)
        change = prepare(stages)
        assert _view(data) == before

        is_complete = stopper.run(change, steps)

        assert _view(data) in (before, after)
        # The same command continues.
        change()
        assert _view(data) == after
        packs = stages.entries.retrieve_packs(INPUTS.trace_id)
        assert [item.status for item in packs] == statuses
        steps += 1
    assert steps > steps_min


def test_given_two_packs_when_one_withdrawn_then_index_and_files_without_it(
    build_stages: Callable[[int], tuple[Path, EvidenceStages]],
) -> None:
    data, stages = build_stages(0)
    first = _publish(stages, CONTENT_REV)
    second = _publish(stages, OTHER_REV)
    place = data / "publish" / "evidence"
    assert _view(data)[1:] == (
        second,
        {first: "superseded", second: "published"},
    )

    stages.withdraw_pack(second)

    assert _view(data)[1:] == (first, {first: "published"})
    assert {item.name for item in place.iterdir()} == {"index.json", first}
    assert (data / "packs" / second / "pack.json").is_file()
