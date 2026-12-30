"""Run the stages S2 and S3 on one trace, without a database.

The stages are the use cases of the product with its real adapters. Only the
catalog is not real: S3 asks it for the class of the trace, and nothing else.
"""

import shutil
import time
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any, Final, cast

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_keys_adapter import (
    FilesystemKeysAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.input_files import read_input_file
from psim_adapters.system_time_adapter import SystemTimeAdapter
from psim_adapters.wireshark.part_decoding import DecodingProcesses
from psim_adapters.wireshark.pcapng_derived_traces_adapter import (
    PcapngDerivedTracesAdapter,
)
from psim_adapters.wireshark.tshark_probe_frames_adapter import (
    TsharkProbeFramesAdapter,
)
from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.decoding.usecases.decipher_trace_use_case import (
    DecipherTraceUseCase,
)
from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.model import DecodeInputs, TopologyMap, Trace
from psim_core.model.artifact_paths import (
    DECIPHER_REPORT_FILE,
    get_manifest_directory,
)
from psim_core.model.node_type_rules import NODE_TYPE_RULES_FILE, NodeTypeRules
from psim_core.model.probe_rules import PROBE_RULES_FILE, ProbeRules
from psim_core.model.run_records import DecipherReport
from psim_core.model.trace_reports import Transport
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)

_STAGES_DIRECTORY: Final = "stages"


class EarlyStages:
    """S2 and S3 with a store of their own below the working directory."""

    def __init__(
        self,
        work_dir: Path,
        content: Path,
        processes: DecodingProcesses,
        inputs: DecodeInputs,
    ) -> None:
        """Take the places, and the inputs of the manifest."""
        self._root = work_dir / _STAGES_DIRECTORY
        self._inputs = inputs
        self._area = processes.area
        self._decoder = _TimedDecoder(processes)
        self._traces = FilesystemTracesAdapter(self._root / "vault")
        self._artifacts = FilesystemArtifactsAdapter(self._root)
        self._rules = read_input_file(content / PROBE_RULES_FILE, ProbeRules)
        self._node_rules = read_input_file(
            content / NODE_TYPE_RULES_FILE, NodeTypeRules
        )

    def probe(self, trace: Path) -> dict[str, Any]:
        """Put the trace in a new store, and run S2 on it.

        The copy into the store does not count.
        """
        shutil.rmtree(self._root, ignore_errors=True)
        self._traces.store(self._inputs.trace_id, trace, [])
        stage = ProbeTraceUseCase(
            decoder=self._decoder,
            traces=self._traces,
            artifacts=self._artifacts,
            keys=FilesystemKeysAdapter(self._root / "keys"),
            rules=self._rules,
            node_rules=self._node_rules,
            wireshark=self._inputs.tools.wireshark,
        )
        start = time.perf_counter()
        stage.execute(self._inputs.trace_id)
        return self._describe(time.perf_counter() - start)

    def decipher(self, topology: TopologyMap) -> dict[str, Any]:
        """Run S3 on the trace and the report that `probe` stored."""
        inputs = self._inputs.model_copy(
            update={"topology_rev": topology.compute_rev()}
        )
        # An older result would make the stage do nothing.
        for old in (self._root / "evidence" / inputs.trace_id).glob("*"):
            if old.name != "probe":
                shutil.rmtree(old)
        for old in (self._root / "vault" / inputs.trace_id).glob("derived/*"):
            old.unlink()
        stage = DecipherTraceUseCase(
            decoder=self._decoder,
            writer=PcapngDerivedTracesAdapter(self._area),
            traces=self._traces,
            entries=cast(ForStoringCatalogEntries, _LabEntries(inputs)),
            artifacts=self._artifacts,
            time=SystemTimeAdapter(),
            recorder=RunRecorder(self._artifacts, SystemTimeAdapter(), "none"),
            rules=self._rules,
        )
        start = time.perf_counter()
        manifest_id = stage.execute(inputs, topology, "measurement").identifier
        seconds = time.perf_counter() - start
        path = get_manifest_directory(inputs.trace_id, manifest_id)
        report = DecipherReport.from_json(
            self._artifacts.retrieve(path / DECIPHER_REPORT_FILE)
        )
        return self._describe(seconds) | {
            "contexts": len(report.nas),
            "opened_messages": sum(nas.deciphered for nas in report.nas),
            "derived_trace": str(
                self._traces.retrieve_derived(inputs.trace_id, manifest_id)
            ),
        }

    def _describe(self, seconds: float) -> dict[str, Any]:
        return {
            "seconds": round(seconds, 2),
            # All passes of tshark end before the first frame comes.
            "tshark_seconds": round(self._decoder.waiting_seconds, 2),
            "frames_with_port": self._decoder.frame_count,
        }


class _TimedDecoder(TsharkProbeFramesAdapter):
    """The decoder of the product. It notes the time to the first frame."""

    waiting_seconds = 0.0
    frame_count = 0

    def decode(
        self,
        trace: Path,
        rules: ProbeRules,
        more_fields: Sequence[str] = (),
        key_log: bytes | None = None,
        transport: Transport | None = None,
    ) -> Iterator[ProbeFrame]:
        start = time.perf_counter()
        self.frame_count = 0
        for frame in super().decode(
            trace, rules, more_fields, key_log, transport
        ):
            if not self.frame_count:
                self.waiting_seconds = time.perf_counter() - start
            self.frame_count += 1
            yield frame


class _LabEntries:
    """The part of the catalog that S3 uses."""

    def __init__(self, inputs: DecodeInputs) -> None:
        self._inputs = inputs

    def retrieve_trace(self, _trace_id: str) -> Trace:
        # S3 reads only the class.
        return Trace.model_construct(trace_class=self._inputs.trace_class)

    def store_manifest(self, *_: object) -> None:
        """Forget the manifest."""
