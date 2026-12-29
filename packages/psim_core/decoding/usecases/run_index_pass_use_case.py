"""Stage S4: write the Message Index of one Decode Manifest."""

from collections.abc import Iterable, Iterator

from psim_core.decoding.ports.for_decoding_message_records import (
    ForDecodingMessageRecords,
)
from psim_core.decoding.ports.for_decoding_probe_frames import Endpoint
from psim_core.model import DecodeReport, MessageRecord
from psim_core.model.artifact_paths import (
    DECIPHER_REPORT_FILE,
    DECODE_REPORT_FILE,
    get_manifest_directory,
)
from psim_core.model.message_record import MessageFlag, Transport
from psim_core.model.run_records import (
    DecipherReport,
    DecodeQualityCounts,
    TLSReason,
    TLSState,
)
from psim_core.model.vocabulary import Stage
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class RunIndexPassUseCase:
    """Decode the derived trace once and count what it has."""

    def __init__(
        self,
        decoder: ForDecodingMessageRecords,
        index: ForIndexingMessages,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        recorder: RunRecorder,
    ) -> None:
        """Take the ports and the recorder that the stage needs."""
        self._decoder = decoder
        self._index = index
        self._entries = entries
        self._artifacts = artifacts
        self._recorder = recorder

    def execute(self, manifest_id: str) -> StageResult:
        """Write the Message Index and complete the Decode Report.

        Returns:
            The `manifest_id`.

        Raises:
            NotFoundError: The manifest does not exist, or S3 is not
                complete.
            ToolError: The decoder failed.
        """
        manifest = self._entries.retrieve_manifest(manifest_id)
        trace_id = manifest.inputs.trace_id
        directory = get_manifest_directory(trace_id, manifest_id)
        # The stage writes this file last, so it marks a complete result.
        report_path = directory / DECODE_REPORT_FILE
        if self._artifacts.exists(report_path):
            return StageResult(manifest_id, was_cached=True)
        deciphered = DecipherReport.from_json(
            self._artifacts.retrieve(directory / DECIPHER_REPORT_FILE)
        )
        with self._recorder.record(manifest, Stage.INDEX):
            counter = _RecordCounter()
            message_count = self._index.store(
                manifest, counter.watch(self._decoder.decode(manifest))
            )
            report = DecodeReport.from_parts(
                _check_connections(deciphered, counter.connections),
                DecodeQualityCounts(
                    frames=self._entries.retrieve_trace(trace_id).frame_count,
                    messages=message_count,
                    malformed=counter.count,
                ),
            )
            self._artifacts.store(report_path, report.to_json())
        return StageResult(manifest_id, was_cached=False)


def _check_connections(
    report: DecipherReport, connections: set[frozenset[str]]
) -> DecipherReport:
    """Withdraw "decrypted" where the index has no message (C.3.6).

    S2 and S4 read the trace with different settings. So only the index
    shows what a person can really read.
    """
    return report.model_copy(
        update={
            "tls": tuple(
                item.model_copy(
                    update={
                        "state": TLSState.FAILED,
                        "reason": TLSReason.VERIFY_FAILED,
                    }
                )
                if item.state is TLSState.DECRYPTED
                and frozenset((item.client, item.server)) not in connections
                else item
                for item in report.tls
            )
        }
    )


class _RecordCounter:
    """Look at the messages while they go into the index."""

    def __init__(self) -> None:
        self.count = 0
        # The two ends of each TCP connection that has a message.
        self.connections: set[frozenset[str]] = set()

    def watch(
        self, records: Iterable[MessageRecord]
    ) -> Iterator[MessageRecord]:
        for record in records:
            if MessageFlag.MALFORMED in record.flags:
                self.count += 1
            if record.transport is Transport.TCP:
                self.connections.add(
                    frozenset(
                        str(Endpoint(address or "", port or 0))
                        for address, port in (
                            (record.src_ip, record.src_port),
                            (record.dst_ip, record.dst_port),
                        )
                    )
                )
            yield record
