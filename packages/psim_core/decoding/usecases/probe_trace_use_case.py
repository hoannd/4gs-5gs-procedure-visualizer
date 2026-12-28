"""Stage S2: find the protocols, the NAS algorithms and the connections."""

from psim_core.decoding.ports.for_decoding_probe_frames import (
    ForDecodingProbeFrames,
)
from psim_core.decoding.probe_analysis import build_probe_report
from psim_core.model.artifact_paths import get_probe_report_path
from psim_core.model.decode_manifest import (
    DECODING_ENGINE_REV,
    WiresharkVersion,
)
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_traces import ForStoringTraces


class ProbeTraceUseCase:
    """Write the Probe report of a merged trace. It makes no manifest."""

    def __init__(
        self,
        decoder: ForDecodingProbeFrames,
        traces: ForStoringTraces,
        artifacts: ForStoringArtifacts,
        rules: ProbeRules,
        wireshark: WiresharkVersion,
    ) -> None:
        """Take the ports, the rules and the version of the decoder."""
        self._decoder = decoder
        self._traces = traces
        self._artifacts = artifacts
        self._rules = rules
        self._wireshark = wireshark

    def execute(self, trace_id: str) -> StageResult:
        """Read the merged trace once and store the report.

        Returns:
            The key of the report. `get_probe_report_path` gives its place.

        Raises:
            NotFoundError: The trace is not in the vault.
            ToolError: The decoder failed.
        """
        merged = self._traces.retrieve(trace_id)
        inputs = ProbeInputs(
            trace_id=trace_id,
            wireshark=self._wireshark,
            # A key log needs the Key Store, which comes later.
            key_ids=(),
            rules_rev=self._rules.compute_rev(),
            engine_rev=DECODING_ENGINE_REV,
        )
        probe_key = inputs.compute_key()
        path = get_probe_report_path(trace_id, probe_key)
        if self._artifacts.exists(path):
            return StageResult(probe_key, was_cached=True)
        report = build_probe_report(
            inputs, self._rules, self._decoder.decode(merged, self._rules)
        )
        self._artifacts.store(path, report.to_json())
        return StageResult(probe_key, was_cached=False)
