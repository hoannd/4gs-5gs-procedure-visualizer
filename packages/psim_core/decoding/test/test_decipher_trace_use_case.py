from pathlib import Path

import pytest

from psim_core.decoding.usecases.decipher_trace_use_case import (
    DecipherTraceUseCase,
)
from psim_core.model import DecodeInputs, DecodeManifest, TopologyMap
from psim_core.model.artifact_paths import get_manifest_directory
from psim_core.model.decode_manifest import DeclaredNASSecurity
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.model.run_records import DecipherReport
from psim_core.model.vocabulary import TraceClass
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.test.catalog_samples import (
    CREATED_AT,
    MANIFEST,
    TRACE,
    TRACE_ID,
)
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.fake_traces_adapter import FakeTracesAdapter
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST, TOPOLOGY

MANIFEST_ID = PLAIN_MANIFEST.manifest_id
DIRECTORY = get_manifest_directory(TRACE_ID, MANIFEST_ID)
MERGED = Path("merged.pcapng")


class _World:
    """The use case and the stores behind it."""

    def __init__(self, directory: Path) -> None:
        self.traces = FakeTracesAdapter()
        self.entries = FakeCatalogEntriesAdapter()
        self.artifacts = FakeArtifactsAdapter(directory)
        time = FakeTimeAdapter(CREATED_AT)
        self.use_case = DecipherTraceUseCase(
            self.traces,
            self.entries,
            self.artifacts,
            time,
            RunRecorder(self.artifacts, time, "image"),
        )

    def add_trace(self) -> None:
        self.traces.store(TRACE_ID, MERGED, [])
        self.entries.store_trace(TRACE)


@pytest.fixture
def world(tmp_path: Path) -> _World:
    return _World(tmp_path)


def test_given_trace_without_keys_when_run_then_all_files_exist(
    world: _World,
) -> None:
    world.add_trace()

    result = world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert result == (MANIFEST_ID, False)
    assert {path.name for path in world.artifacts.files} == {
        "manifest.json",
        "topology.json",
        "decipher-report.json",
        "run.json",
    }
    stored = world.artifacts.retrieve(DIRECTORY / "manifest.json")
    assert DecodeManifest.from_json(stored) == PLAIN_MANIFEST
    stored = world.artifacts.retrieve(DIRECTORY / "topology.json")
    assert TopologyMap.from_json(stored).compute_rev() == INPUTS.topology_rev
    stored = world.artifacts.retrieve(DIRECTORY / "decipher-report.json")
    assert DecipherReport.from_json(stored).derived_trace.id == TRACE_ID
    assert world.traces.retrieve_derived(TRACE_ID, MANIFEST_ID) == MERGED
    assert world.entries.retrieve_manifest(MANIFEST_ID) == PLAIN_MANIFEST


def test_given_complete_result_when_run_again_then_nothing_changes(
    world: _World,
) -> None:
    world.add_trace()
    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")
    before = dict(world.artifacts.files)

    result = world.use_case.execute(INPUTS, TOPOLOGY, "custodian02")

    assert result == (MANIFEST_ID, True)
    assert world.artifacts.files == before


def test_given_run_that_stopped_when_run_again_then_result_is_complete(
    world: _World,
) -> None:
    world.entries.store_trace(TRACE)
    with pytest.raises(NotFoundError):
        world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")
    assert not world.artifacts.exists(DIRECTORY / "decipher-report.json")

    world.traces.store(TRACE_ID, MERGED, [])
    result = world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert result == (MANIFEST_ID, False)
    assert world.artifacts.exists(DIRECTORY / "decipher-report.json")


@pytest.mark.parametrize(
    ("inputs", "topology"),
    [
        pytest.param(
            INPUTS.model_copy(update={"trace_class": TraceClass.REAL}),
            TOPOLOGY,
            id="other_trace_class",
        ),
        pytest.param(
            INPUTS,
            TOPOLOGY.model_copy(update={"trace": f"sha256:{'0' * 64}"}),
            id="topology_of_other_trace",
        ),
        pytest.param(
            INPUTS,
            TOPOLOGY.model_copy(update={"nodes": TOPOLOGY.nodes[:1]}),
            id="other_topology_revision",
        ),
        pytest.param(MANIFEST.inputs, TOPOLOGY, id="keys"),
        pytest.param(
            INPUTS.model_copy(
                update={
                    "nas_declared": (
                        DeclaredNASSecurity(context="nas-1", ciphering="NEA0"),
                    )
                }
            ),
            TOPOLOGY,
            id="declared_algorithm",
        ),
    ],
)
def test_given_inputs_that_do_not_fit_when_run_then_refused(
    world: _World, inputs: DecodeInputs, topology: TopologyMap
) -> None:
    world.add_trace()

    with pytest.raises(InputDataError):
        world.use_case.execute(inputs, topology, "custodian01")

    assert world.artifacts.files == {}


def test_given_unknown_trace_when_run_then_not_found(world: _World) -> None:
    with pytest.raises(NotFoundError):
        world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")
