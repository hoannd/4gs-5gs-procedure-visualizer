"""Stage S3: fix the Decode Manifest and make the derived trace."""

from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from typing import Final

from psim_core.decoding.nas_contexts import NASContext, NASContexts
from psim_core.decoding.ports.for_decoding_probe_frames import (
    ForDecodingProbeFrames,
)
from psim_core.decoding.ports.for_writing_derived_traces import (
    ForWritingDerivedTraces,
    FrameChange,
)
from psim_core.model import DecodeInputs, DecodeManifest, TopologyMap
from psim_core.model.artifact_paths import (
    DECIPHER_REPORT_FILE,
    MANIFEST_FILE,
    TOPOLOGY_FILE,
    get_manifest_directory,
    get_probe_report_path,
)
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.run_records import (
    DecipherReport,
    DerivedTrace,
    NASContextReport,
)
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

# A message in more than one frame (table E4-6).
_FRAGMENTED: Final = "nas_fragmented"


class DecipherTraceUseCase:
    """Write everything that S4 needs below one `manifest_id`.

    This version takes only traces without keys. It opens the NAS messages
    whose algorithm is null: they are in clear text, but their header says
    "ciphered". A trace without such messages is its own derived trace.
    """

    def __init__(  # noqa: PLR0913, PLR0917 - one for each port
        self,
        decoder: ForDecodingProbeFrames,
        writer: ForWritingDerivedTraces,
        traces: ForStoringTraces,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        time: ForReadingTime,
        recorder: RunRecorder,
        rules: ProbeRules,
    ) -> None:
        """Take the ports, the recorder and the rules of the Probe."""
        self._decoder = decoder
        self._writer = writer
        self._traces = traces
        self._entries = entries
        self._artifacts = artifacts
        self._time = time
        self._recorder = recorder
        self._rules = rules

    def execute(
        self,
        inputs: DecodeInputs,
        topology: TopologyMap,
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
            ToolError: The decoder failed, or the merged trace is damaged.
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
                manifest, self._retrieve_probe_report(inputs)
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

    def _retrieve_probe_report(self, inputs: DecodeInputs) -> ProbeReport:
        probe_inputs = ProbeInputs.from_decode_inputs(
            inputs, self._rules.compute_rev()
        )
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
        merged = self._traces.retrieve(trace_id)
        null_algorithms = self._rules.list_null_algorithms()
        if any(
            context.ciphering in null_algorithms and context.ciphered
            for context in probe.nas
        ):
            opened: Counter[str] = Counter()
            contexts = NASContexts(self._rules.nas)
            with self._writer.write(
                merged, self._list_changes(merged, contexts, opened)
            ) as derived:
                self._traces.store_derived(trace_id, manifest_id, derived.path)
            missed = Counter(change.context for change in derived.missed)
            derived_id = derived.trace_id
            nas = tuple(
                _add_counts(
                    context, opened[context.context], missed[context.context]
                )
                for context in contexts.build_reports()
            )
        else:
            self._traces.store_derived(trace_id, manifest_id, merged)
            derived_id = trace_id
            nas = probe.nas
        return DecipherReport(
            schema_version=1,
            manifest_id=manifest_id,
            nas=nas,
            tls=probe.tls,
            derived_trace=DerivedTrace(
                id=derived_id, file=f"derived/{manifest_id}.pcapng"
            ),
        )

    def _list_changes(
        self, merged: Path, contexts: NASContexts, counts: Counter[str]
    ) -> Iterator[FrameChange]:
        """Yield the messages to open, and count them by context.

        The contexts have more messages than in the Probe report: only this
        reading shows the temporary ID that joins two connections of a UE.
        """
        rules = self._rules.build_decipher_rules()
        for frame in self._decoder.decode(merged, rules):
            for message in contexts.add(frame):
                context = message.context
                if context is None or not context.is_null:
                    continue
                plain = context.rules.build_plain_message(message.data)
                if plain is not None:
                    counts[context.name] += 1
                    yield FrameChange(
                        frame=frame.number,
                        old=message.data,
                        new=plain,
                        context=context.name,
                        comment=_describe_change(context),
                    )


def _describe_change(context: NASContext) -> str:
    report = context.build_report()
    return (
        f"PSIM: {report.context}, {report.ciphering} from {report.source}, "
        "changed the NAS security header type to not ciphered"
    )


def _add_counts(
    context: NASContextReport, wanted: int, missed: int
) -> NASContextReport:
    """Return the report of a context after S3 opened its messages."""
    opened = wanted - missed
    return context.model_copy(
        update={
            "deciphered": opened,
            "ciphered": context.ciphered - opened,
            "ciphered_reasons": {_FRAGMENTED: missed} if missed else {},
        }
    )
