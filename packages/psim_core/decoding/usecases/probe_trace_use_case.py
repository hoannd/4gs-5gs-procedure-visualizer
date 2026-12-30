"""Stage S2: find the protocols, the NAS algorithms and the connections."""

from collections.abc import Sequence
from pathlib import PurePosixPath

from psim_core.decoding.ports.for_decoding_probe_frames import (
    ForDecodingProbeFrames,
)
from psim_core.decoding.probe_analysis import build_probe_report
from psim_core.decoding.topology_analysis import TopologyAnalysis
from psim_core.model.artifact_paths import (
    get_probe_report_path,
    get_topology_draft_path,
)
from psim_core.model.decode_manifest import (
    DECODING_ENGINE_REV,
    WiresharkVersion,
)
from psim_core.model.key_log import join_key_logs, read_secret_labels
from psim_core.model.node_type_rules import NodeTypeRules
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.topology_draft import TopologyDraft, TopologyDraftInputs
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_keys import ForStoringKeys
from psim_core.ports.for_storing_traces import ForStoringTraces


class ProbeTraceUseCase:
    """Write the Probe report of a merged trace, and suggest its nodes.

    The stage makes no manifest. The draft of the Topology Map is a file of
    its own, so new rules for it do not change the key of the report.
    """

    def __init__(  # noqa: PLR0913, PLR0917 - one for each port or input
        self,
        decoder: ForDecodingProbeFrames,
        traces: ForStoringTraces,
        artifacts: ForStoringArtifacts,
        keys: ForStoringKeys,
        rules: ProbeRules,
        node_rules: NodeTypeRules,
        wireshark: WiresharkVersion,
    ) -> None:
        """Take the ports, the rules and the version of the decoder."""
        self._decoder = decoder
        self._traces = traces
        self._artifacts = artifacts
        self._keys = keys
        self._rules = rules
        self._node_rules = node_rules
        self._wireshark = wireshark

    def execute(
        self, trace_id: str, key_ids: Sequence[str] = ()
    ) -> StageResult:
        """Read the merged trace once, and store the report and the draft.

        Args:
            trace_id: The trace.
            key_ids: Key logs of the TLS connections, if there are any.

        Returns:
            The key of the report. `get_probe_report_path` gives its place,
            and `retrieve_draft` gives the draft.

        Raises:
            NotFoundError: The trace is not in the vault, or a key is not
                in the Key Store.
            ToolError: The decoder failed.
        """
        merged = self._traces.retrieve(trace_id)
        inputs = ProbeInputs(
            trace_id=trace_id,
            wireshark=self._wireshark,
            key_ids=tuple(sorted(set(key_ids))),
            rules_rev=self._rules.compute_rev(),
            engine_rev=DECODING_ENGINE_REV,
        )
        probe_key = inputs.compute_key()
        path = get_probe_report_path(trace_id, probe_key)
        draft_inputs = self._build_draft_inputs(trace_id, probe_key)
        draft_path = _get_draft_path(draft_inputs)
        has_report = self._artifacts.exists(path)
        if has_report and self._artifacts.exists(draft_path):
            return StageResult(probe_key, was_cached=True)
        analysis = TopologyAnalysis(self._node_rules, self._rules)
        key_log = self._retrieve_key_log(inputs.key_ids)
        frames = self._decoder.decode(
            merged, self._rules, self._node_rules.list_fields(), key_log
        )
        report = build_probe_report(
            inputs,
            self._rules,
            analysis.watch(frames),
            {} if key_log is None else read_secret_labels(key_log),
        )
        self._artifacts.store(
            draft_path, analysis.build_draft(draft_inputs).to_json()
        )
        if not has_report:
            self._artifacts.store(path, report.to_json())
        return StageResult(probe_key, was_cached=False)

    def _retrieve_key_log(self, key_ids: tuple[str, ...]) -> bytes | None:
        if not key_ids:
            return None
        return join_key_logs(
            tuple(self._keys.retrieve(key_id) for key_id in key_ids)
        )

    def retrieve_draft(self, trace_id: str, probe_key: str) -> TopologyDraft:
        """Return the draft that belongs to a report and to the rules.

        Raises:
            NotFoundError: The stage did not run with these rules.
        """
        path = _get_draft_path(self._build_draft_inputs(trace_id, probe_key))
        return TopologyDraft.from_json(self._artifacts.retrieve(path))

    def _build_draft_inputs(
        self, trace_id: str, probe_key: str
    ) -> TopologyDraftInputs:
        return TopologyDraftInputs.build(
            trace_id, probe_key, self._node_rules.compute_rev()
        )


def _get_draft_path(inputs: TopologyDraftInputs) -> PurePosixPath:
    return get_topology_draft_path(
        inputs.trace_id, inputs.probe_key, inputs.compute_key()
    )
