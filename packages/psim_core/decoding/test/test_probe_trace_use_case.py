from pathlib import Path

import pytest

from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.model.artifact_paths import get_probe_report_path
from psim_core.model.errors import NotFoundError
from psim_core.model.node_type_rules import NodeTypeRules
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.trace_reports import ProbeReport
from psim_core.test.catalog_samples import TRACE_ID
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_keys_adapter import FakeKeysAdapter
from psim_core.test.fake_probe_frames_adapter import FakeProbeFramesAdapter
from psim_core.test.fake_traces_adapter import FakeTracesAdapter
from psim_core.test.pipeline_samples import INPUTS
from psim_core.test.probe_samples import NODE_RULES, RULES, build_frame

MERGED = Path("merged.pcapng")


class _World:
    """The use case and the stores behind it."""

    def __init__(self, directory: Path) -> None:
        self.decoder = FakeProbeFramesAdapter(
            [build_frame(1, fields={"radio.code": "4"})]
        )
        self.traces = FakeTracesAdapter()
        self.keys = FakeKeysAdapter()
        self.artifacts = FakeArtifactsAdapter(directory)

    def build(
        self,
        rules: ProbeRules = RULES,
        node_rules: NodeTypeRules = NODE_RULES,
    ) -> ProbeTraceUseCase:
        return ProbeTraceUseCase(
            self.decoder,
            self.traces,
            self.artifacts,
            self.keys,
            rules,
            node_rules,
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
    assert len(world.artifacts.files) == 4


def test_given_other_node_rules_when_probed_then_only_second_draft(
    world: _World,
) -> None:
    first = world.build().execute(TRACE_ID)
    rules = NODE_RULES.model_copy(update={"messages": ()})
    use_case = world.build(node_rules=rules)

    second = use_case.execute(TRACE_ID)

    assert second == (first.identifier, False)
    assert len(world.artifacts.files) == 3
    draft = use_case.retrieve_draft(TRACE_ID, second.identifier)
    assert draft.inputs.rules_rev == rules.compute_rev()
    assert [node.address for node in draft.nodes] == ["192.0.2.1", "192.0.2.2"]


def test_given_no_run_when_draft_is_asked_then_not_found(world: _World) -> None:
    with pytest.raises(NotFoundError):
        world.build().retrieve_draft(TRACE_ID, "0123456789ab")


def test_given_unknown_trace_when_probed_then_not_found(
    tmp_path: Path,
) -> None:
    with pytest.raises(NotFoundError):
        _World(tmp_path).build().execute(TRACE_ID)


def test_given_key_logs_when_probed_then_decoder_gets_all_of_them(
    world: _World,
) -> None:
    lines = [f"ONLY {digit * 64} {'ab' * 24}".encode() for digit in "12"]
    world.keys.store("k-2", lines[1])
    world.keys.store("k-1", lines[0] + b"\n")
    without = world.build().execute(TRACE_ID)

    first = world.build().execute(TRACE_ID, ["k-2", "k-1"])
    second = world.build().execute(TRACE_ID, ["k-1", "k-2", "k-1"])

    assert first.identifier != without.identifier
    assert second == (first.identifier, True)
    assert world.decoder.key_logs == [None, b"\n".join([*lines, b""])]


def test_given_unknown_key_when_probed_then_not_found(world: _World) -> None:
    with pytest.raises(NotFoundError, match="k-9"):
        world.build().execute(TRACE_ID, ["k-9"])
