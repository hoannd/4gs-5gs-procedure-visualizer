"""The Index pass with tshark (SAD C.4.3 and C.4.6)."""

from collections.abc import Iterator

from psim_adapters.wireshark.decoding_setup import DecodingSetup
from psim_adapters.wireshark.part_decoding import (
    DecodingProcesses,
    RecordSource,
    decode_trace,
)
from psim_adapters.wireshark.pdu_carriers import CARRIER_FIELDS
from psim_adapters.wireshark.trace_lanes import PartSizes
from psim_core.decoding.notifications import NotificationNamer
from psim_core.decoding.raw_pdu import FieldRequest
from psim_core.model import DecodeManifest, MessageRecord, TopologyMap
from psim_core.model.artifact_paths import (
    NAS_NOTES_FILE,
    TOPOLOGY_FILE,
    get_manifest_directory,
)
from psim_core.model.nas_notes import NASNotes
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_traces import ForStoringTraces


class TsharkMessageRecordsAdapter:
    """Adapter of ForDecodingMessageRecords."""

    def __init__(
        self,
        setup: DecodingSetup,
        traces: ForStoringTraces,
        artifacts: ForStoringArtifacts,
        processes: DecodingProcesses,
        sizes: PartSizes = PartSizes(),  # noqa: B008 - it cannot change
    ) -> None:
        """Take the content, the stores with the results of S3, and limits."""
        self._setup = setup
        self._traces = traces
        self._artifacts = artifacts
        self._processes = processes
        self._sizes = sizes

    def decode(self, manifest: DecodeManifest) -> Iterator[MessageRecord]:
        """Return a record for each message of the derived trace."""
        trace_id = manifest.inputs.trace_id
        directory = get_manifest_directory(trace_id, manifest.manifest_id)
        source = RecordSource(
            self._setup.rules,
            TopologyMap.from_json(
                self._artifacts.retrieve(directory / TOPOLOGY_FILE)
            ),
            self._setup.build_profile(manifest),
            build_field_request(self._setup),
            NASNotes.from_json(
                self._artifacts.retrieve(directory / NAS_NOTES_FILE)
            ),
        )
        trace = self._traces.retrieve_derived(trace_id, manifest.manifest_id)
        # A notification and the request that gave its address can be in two
        # parts, so this step sees the records of all parts.
        return NotificationNamer(self._setup.rules.adapters).name(
            decode_trace(source, trace, self._processes, self._sizes)
        )


def build_field_request(setup: DecodingSetup) -> FieldRequest:
    """Return the fields of the adapters and of the layers below."""
    return FieldRequest(
        CARRIER_FIELDS,
        {
            protocol: tuple(
                name for name in fields if name not in CARRIER_FIELDS
            )
            for protocol, fields in setup.rules.list_fields().items()
        },
    )
