"""Stage S3: fix the Decode Manifest and make the derived trace."""

from collections import Counter
from collections.abc import Iterator
from pathlib import Path

from psim_core.decoding.data_sources import COMMENT_PREFIX
from psim_core.decoding.nas_contexts import (
    NASContext,
    NASContexts,
    NASMessage,
)
from psim_core.decoding.ports.for_decoding_probe_frames import (
    ForDecodingProbeFrames,
)
from psim_core.decoding.ports.for_writing_derived_traces import (
    ForWritingDerivedTraces,
    FrameChange,
)
from psim_core.decoding.probe_reports import retrieve_probe_report
from psim_core.model import DecodeInputs, DecodeManifest, TopologyMap
from psim_core.model.artifact_paths import (
    DECIPHER_REPORT_FILE,
    MANIFEST_FILE,
    NAS_NOTES_FILE,
    TOPOLOGY_FILE,
    get_manifest_directory,
)
from psim_core.model.decode_manifest import build_key_log_scope
from psim_core.model.errors import InputDataError, ToolError
from psim_core.model.nas_notes import CipheredReason, NASNote, NASNotes
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.run_records import (
    DecipherReport,
    DerivedTrace,
    NASContextReport,
)
from psim_core.model.trace_reports import ProbeReport, Transport
from psim_core.model.vocabulary import KeyKind, Stage
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_traces import ForStoringTraces


class _Reading:
    """What one reading of the trace finds."""

    def __init__(self, rules: ProbeRules) -> None:
        self.contexts = NASContexts(rules.nas)
        # The messages to open, by context.
        self.opened: Counter[str] = Counter()
        # Why S3 left messages ciphered, by context.
        self.left: dict[str, Counter[CipheredReason]] = {}
        # What S4 and S8 must know, by frame and place in the frame.
        self.notes: dict[tuple[int, int | None], CipheredReason | None] = {}
        # The frames with each protocol that carries NAS messages.
        self.carriers: Counter[str] = Counter()

    def note(self, frame: int, message: NASMessage) -> None:
        """Keep why nobody can read a ciphered part of the message."""
        reason = _find_reason(message)
        key = (frame, message.place)
        # A frame can have several PDUs in one signalling message.
        self.notes[key] = self.notes.get(key) or reason
        context = message.context
        if context is not None and message.is_ciphered and reason is not None:
            self.left.setdefault(context.name, Counter())[reason] += 1

    def note_missed(self, change: FrameChange) -> None:
        """Keep that the bytes of a message are not in one frame."""
        reason = CipheredReason.FRAGMENTED
        self.notes[change.frame, change.message] = reason
        self.left.setdefault(change.context, Counter())[reason] += 1
        self.opened[change.context] -= 1

    def build_reports(self) -> tuple[NASContextReport, ...]:
        """Return the contexts, with the counts after S3."""
        return tuple(
            report.model_copy(
                update={
                    "deciphered": self.opened[report.context],
                    "ciphered": report.ciphered - self.opened[report.context],
                    "ciphered_reasons": {
                        reason.value: count
                        for reason, count in sorted(
                            self.left.get(report.context, {}).items()
                        )
                    },
                }
            )
            for report in self.contexts.build_reports()
        )

    def build_notes(self, manifest_id: str) -> NASNotes:
        """Return the notes in the order of the trace."""
        return NASNotes(
            schema_version=1,
            manifest_id=manifest_id,
            notes=tuple(
                NASNote(frame=frame, reason=reason)
                if place is None
                else NASNote(frame=frame, message=place, reason=reason)
                for (frame, place), reason in self.notes.items()
            ),
        )


class DecipherTraceUseCase:
    """Write everything that S4 needs below one `manifest_id`.

    This version takes key logs of TLS, and no other key. S4 and S8 give the
    key log to Wireshark, so the derived trace has no secret.

    S3 opens the NAS messages whose algorithm is null: they are in clear
    text, but their header says "ciphered". A trace without such messages is
    its own derived trace.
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
                Map, or they have a key that this version cannot use.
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
            report, notes = self._make_derived_trace(
                manifest,
                retrieve_probe_report(
                    self._artifacts, inputs, self._rules.compute_rev()
                ),
            )
            self._artifacts.store(directory / NAS_NOTES_FILE, notes.to_json())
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
        wanted = build_key_log_scope(inputs.trace_id)
        if inputs.nas_declared or any(
            key.kind is not KeyKind.TLS_KEYLOG for key in inputs.keys
        ):
            raise InputDataError(
                "this version cannot decipher NAS, so the inputs must have "
                "no NAS key and no declared algorithm"
            )
        for key in inputs.keys:
            if key.scope != wanted:
                raise InputDataError(f"{key.key_id} belongs to another trace")

    def _make_derived_trace(
        self, manifest: DecodeManifest, probe: ProbeReport
    ) -> tuple[DecipherReport, NASNotes]:
        trace_id = manifest.inputs.trace_id
        manifest_id = manifest.manifest_id
        merged = self._traces.retrieve(trace_id)
        null_algorithms = self._rules.list_null_algorithms()
        if any(context.ciphering in null_algorithms for context in probe.nas):
            derived_id, reading = self._open_messages(
                manifest, merged, probe, Transport.SCTP
            )
        else:
            self._traces.store_derived(trace_id, manifest_id, merged)
            derived_id = trace_id
            reading = self._read_notes(merged, probe)
        report = DecipherReport(
            schema_version=1,
            manifest_id=manifest_id,
            nas=reading.build_reports(),
            tls=probe.tls,
            derived_trace=DerivedTrace(
                id=derived_id, file=f"derived/{manifest_id}.pcapng"
            ),
        )
        return report, reading.build_notes(manifest_id)

    def _open_messages(
        self,
        manifest: DecodeManifest,
        merged: Path,
        probe: ProbeReport,
        transport: Transport | None,
    ) -> tuple[str, _Reading]:
        """Store the derived trace, and return its ID and what S3 read.

        S2 read all frames, so it knows how many carry NAS messages. When
        the frames of one transport are fewer, the others are in a tunnel
        (ADR-PSIM-049). Then S3 reads all frames too.
        """
        reading = _Reading(self._rules)
        with self._writer.write(
            merged, self._list_changes(merged, reading, transport)
        ) as derived:
            is_complete = (
                transport is None
                or reading.carriers == self._count_carriers(probe)
            )
            if is_complete:
                self._traces.store_derived(
                    manifest.inputs.trace_id, manifest.manifest_id, derived.path
                )
        if not is_complete:
            return self._open_messages(manifest, merged, probe, None)
        for change in derived.missed:
            reading.note_missed(change)
        return derived.trace_id, reading

    def _read_notes(self, merged: Path, probe: ProbeReport) -> _Reading:
        """Read a trace in which S3 opens no message."""
        reading = _Reading(self._rules)
        carriers = self._count_carriers(probe)
        if not carriers:
            return reading
        for transport in (Transport.SCTP, None):
            reading = _Reading(self._rules)
            for _ in self._list_changes(merged, reading, transport):
                raise ToolError("S3 found a null algorithm that S2 did not")
            if reading.carriers == carriers:
                break
        return reading

    def _count_carriers(self, probe: ProbeReport) -> Counter[str]:
        names = {item.name for item in self._rules.list_nas_carriers()}
        counts: Counter[str] = Counter()
        for item in probe.protocols:
            if item.protocol in names:
                counts[item.protocol] += item.frames
        return counts

    def _list_changes(
        self, merged: Path, reading: _Reading, transport: Transport | None
    ) -> Iterator[FrameChange]:
        """Yield the messages to open, and note what is known of each one.

        The contexts have more messages than in the Probe report: only this
        reading shows the temporary ID that joins two connections of a UE.
        """
        rules = self._rules.build_decipher_rules()
        carriers = rules.list_nas_carriers()
        for frame in self._decoder.decode(merged, rules, transport=transport):
            for carrier in carriers:
                if carrier.count_field in frame.fields:
                    reading.carriers[carrier.name] += 1
            for message in reading.contexts.add(frame):
                reading.note(frame.number, message)
                context = message.context
                if context is None or not context.is_null:
                    continue
                plain = context.rules.build_plain_message(message.data)
                if plain is not None:
                    reading.opened[context.name] += 1
                    yield FrameChange(
                        frame=frame.number,
                        old=message.data,
                        new=plain,
                        context=context.name,
                        comment=_describe_change(context),
                        message=message.place,
                    )


def _describe_change(context: NASContext) -> str:
    report = context.build_report()
    return (
        f"{COMMENT_PREFIX}{report.context}, "
        f"{report.ciphering} from {report.source}, "
        "changed the NAS security header type to not ciphered"
    )


def _find_reason(message: NASMessage) -> CipheredReason | None:
    """Return why a ciphered part of the message is not readable."""
    context = message.context or message.named_context
    if context is None:
        return CipheredReason.NO_CONTEXT
    if not context.is_null:
        return CipheredReason.NO_KEY
    if not message.is_ciphered:
        return None
    if message.context is None:
        # S3 opens only the messages of a connection with both IDs.
        return CipheredReason.NO_CONTEXT
    is_changed = context.rules.build_plain_message(message.data) is not None
    return None if is_changed else CipheredReason.PARTLY_CIPHERED
