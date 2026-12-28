from pathlib import Path

import pytest

from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.model.artifact_paths import get_probe_report_path
from psim_core.model.errors import NotFoundError
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.trace_reports import ProbeReport
from psim_core.test.catalog_samples import TRACE_ID
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_probe_frames_adapter import FakeProbeFramesAdapter
from psim_core.test.fake_traces_adapter import FakeTracesAdapter
from psim_core.test.pipeline_samples import INPUTS
from psim_core.test.probe_samples import RULES, build_frame

MERGED = Path("merged.pcapng")


class _World:
    """The use case and the stores behind it."""

    def __init__(self, directory: Path) -> None:
        self.decoder = FakeProbeFramesAdapter(
            [build_frame(1, fields={"radio.code": "4"})]
        )
        self.traces = FakeTracesAdapter()
        self.artifacts = FakeArtifactsAdapter(directory)

    def build(self, rules: ProbeRules = RULES) -> ProbeTraceUseCase:
        return ProbeTraceUseCase(
            self.decoder,
            self.traces,
            self.artifacts,
            rules,
            INPUTS.tools.wireshark,
        )


@pytest.fixture
def world(tmp_path: Path) -> _World:
    world = _World(tmp_path)
    world.traces.store(TRACE_ID, MERGED, [])
    return world


def test_given_trace_when_probed_then_s3_finds_the_report(
    world: _World,
) -> None:
    key, was_cached = world.build().execute(TRACE_ID)

    # S3 calculates the same key from the inputs of the manifest.
    wanted = ProbeInputs.from_decode_inputs(INPUTS, RULES.compute_rev())
    assert (key, was_cached) == (wanted.compute_key(), False)
    data = world.artifacts.retrieve(get_probe_report_path(TRACE_ID, key))
    assert ProbeReport.from_json(data).protocols[0].protocol == "radio"
    assert world.decoder.calls == [MERGED]


def test_given_report_when_probed_again_then_decoder_rests(
    world: _World,
) -> None:
    first = world.build().execute(TRACE_ID)

    assert world.build().execute(TRACE_ID) == (first.identifier, True)
    assert len(world.decoder.calls) == 1


def test_given_other_rules_when_probed_then_second_report(
    world: _World,
) -> None:
    first = world.build().execute(TRACE_ID)
    rules = RULES.model_copy(update={"signalling": RULES.signalling[1:]})

    second = world.build(rules).execute(TRACE_ID)

    assert second.identifier != first.identifier
    assert len(world.artifacts.files) == 2


def test_given_unknown_trace_when_probed_then_not_found(
    tmp_path: Path,
) -> None:
    with pytest.raises(NotFoundError):
        _World(tmp_path).build().execute(TRACE_ID)
