"""Stage S3: fix the Decode Manifest and make the derived trace."""

from psim_core.model import DecodeInputs, DecodeManifest, TopologyMap
from psim_core.model.artifact_paths import (
    DECIPHER_REPORT_FILE,
    MANIFEST_FILE,
    TOPOLOGY_FILE,
    get_manifest_directory,
    get_probe_report_path,
)
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.model.run_records import DecipherReport, DerivedTrace
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.trace_reports import ProbeReport
from psim_core.model.vocabulary import Stage
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_traces import ForStoringTraces


class DecipherTraceUseCase:
    """Write everything that S4 needs below one `manifest_id`.

    This version takes only traces without keys. Their derived trace has the
    frames of the merged trace, so it is the same file.
    """

    def __init__(
        self,
        traces: ForStoringTraces,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        time: ForReadingTime,
        recorder: RunRecorder,
    ) -> None:
        """Take the ports and the recorder that the stage needs."""
        self._traces = traces
        self._entries = entries
        self._artifacts = artifacts
        self._time = time
        self._recorder = recorder

    def execute(
        self,
        inputs: DecodeInputs,
        topology: TopologyMap,
        probe_rules_rev: str,
        created_by: str,
    ) -> StageResult:
        """Store the manifest, the Topology Map and the derived trace.

        The Probe rules are a file of `content/adapters/`, so `adapter_rev`
        in the inputs covers them.

        Returns:
            The `manifest_id`.

        Raises:
            InputDataError: The inputs do not fit the trace or the Topology
                Map, or they have a key.
            NotFoundError: The trace is not in the catalog or in the vault,
                or it has no Probe report for these inputs.
        """
        self._check_inputs(inputs, topology)
        manifest = DecodeManifest.from_inputs(inputs)
        self._entries.store_manifest(manifest, created_by, self._time.read())
        directory = get_manifest_directory(
            inputs.trace_id, manifest.manifest_id
        )
        # The stage writes this file last, so it marks a complete result.
        report_path = directory / DECIPHER_REPORT_FILE
        if self._artifacts.exists(report_path):
            return StageResult(manifest.manifest_id, was_cached=True)
        with self._recorder.record(manifest, Stage.DECIPHER):
            self._artifacts.store(directory / MANIFEST_FILE, manifest.to_json())
            self._artifacts.store(directory / TOPOLOGY_FILE, topology.to_json())
            report = self._make_derived_trace(
                manifest, self._retrieve_probe_report(inputs, probe_rules_rev)
            )
            self._artifacts.store(report_path, report.to_json())
        return StageResult(manifest.manifest_id, was_cached=False)

    def _check_inputs(
        self, inputs: DecodeInputs, topology: TopologyMap
    ) -> None:
        trace = self._entries.retrieve_trace(inputs.trace_id)
        if inputs.trace_class is not trace.trace_class:
            raise InputDataError(
                f"the trace has the class {trace.trace_class}, "
                f"the inputs have {inputs.trace_class}"
            )
        if topology.trace != inputs.trace_id:
            raise InputDataError("the Topology Map belongs to another trace")
        topology_rev = topology.compute_rev()
        if inputs.topology_rev != topology_rev:
            raise InputDataError(
                f"the Topology Map has the revision {topology_rev}, "
                f"the inputs have {inputs.topology_rev}"
            )
        if inputs.keys or inputs.nas_declared:
            raise InputDataError(
                "this version cannot decipher, so the inputs must have no "
                "key and no declared algorithm"
            )

    def _retrieve_probe_report(
        self, inputs: DecodeInputs, rules_rev: str
    ) -> ProbeReport:
        probe_inputs = ProbeInputs.from_decode_inputs(inputs, rules_rev)
        path = get_probe_report_path(
            inputs.trace_id, probe_inputs.compute_key()
        )
        if not self._artifacts.exists(path):
            raise NotFoundError(
                "the trace has no Probe report for these inputs, "
                "run `psim probe` first"
            )
        return ProbeReport.from_json(self._artifacts.retrieve(path))

    def _make_derived_trace(
        self, manifest: DecodeManifest, probe: ProbeReport
    ) -> DecipherReport:
        trace_id = manifest.inputs.trace_id
        manifest_id = manifest.manifest_id
        self._traces.store_derived(
            trace_id, manifest_id, self._traces.retrieve(trace_id)
        )
        return DecipherReport(
            schema_version=1,
            manifest_id=manifest_id,
            # Nothing is deciphered, so the counts of Probe are still true.
            nas=probe.nas,
            tls=probe.tls,
            derived_trace=DerivedTrace(
                id=trace_id, file=f"derived/{manifest_id}.pcapng"
            ),
        )
