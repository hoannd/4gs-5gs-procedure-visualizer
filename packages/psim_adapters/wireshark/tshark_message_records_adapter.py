"""The Index pass with tshark (SAD C.4.3)."""

from collections.abc import Iterator
from decimal import Decimal
from typing import Final

from psim_adapters.wireshark.decoding_setup import DecodingSetup
from psim_adapters.wireshark.tshark_pdu_reader import TsharkPDUReader
from psim_core.decoding.message_ends import MessageEndsFinder, PDUCarrier
from psim_core.decoding.message_records import (
    CarriedPDU,
    MessageRecordBuilder,
)
from psim_core.decoding.raw_pdu import FieldRequest, FieldValues
from psim_core.model import DecodeManifest, MessageRecord, TopologyMap
from psim_core.model.artifact_paths import (
    TOPOLOGY_FILE,
    get_manifest_directory,
)
from psim_core.model.message_record import Transport
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_traces import ForStoringTraces

_TIME: Final = "frame.time_epoch"
_INTERFACE: Final = "frame.interface_id"
_LENGTH: Final = "frame.len"
_CAPTURED_LENGTH: Final = "frame.cap_len"
_TRANSPORTS: Final = (Transport.SCTP, Transport.UDP, Transport.TCP)
_RETRANSMISSIONS: Final = (
    "sctp.retransmission",
    "tcp.analysis.retransmission",
)
_CARRIER_FIELDS: Final = (
    _TIME,
    _INTERFACE,
    _LENGTH,
    _CAPTURED_LENGTH,
    "ip.src",
    "ip.dst",
    "ipv6.src",
    "ipv6.dst",
    *(f"{name}.srcport" for name in _TRANSPORTS),
    *(f"{name}.dstport" for name in _TRANSPORTS),
    "tcp.stream",
    *_RETRANSMISSIONS,
)


class TsharkMessageRecordsAdapter:
    """Adapter of ForDecodingMessageRecords."""

    def __init__(
        self,
        setup: DecodingSetup,
        traces: ForStoringTraces,
        artifacts: ForStoringArtifacts,
    ) -> None:
        """Take the content, and the stores with the results of S3."""
        self._setup = setup
        self._traces = traces
        self._artifacts = artifacts

    def decode(self, manifest: DecodeManifest) -> Iterator[MessageRecord]:
        """Read the derived trace once and return a record for each PDU."""
        rules = self._setup.rules
        trace_id = manifest.inputs.trace_id
        reader = TsharkPDUReader(
            rules.dissection,
            rules.frame_lists,
            self._setup.build_profile(manifest),
        )
        directory = get_manifest_directory(trace_id, manifest.manifest_id)
        topology = TopologyMap.from_json(
            self._artifacts.retrieve(directory / TOPOLOGY_FILE)
        )
        builder = MessageRecordBuilder(
            rules.adapters, MessageEndsFinder(topology, rules.interfaces)
        )
        trace = self._traces.retrieve_derived(trace_id, manifest.manifest_id)
        pdus = reader.read(trace, build_field_request(self._setup))
        return builder.build(
            CarriedPDU(pdu, read_carrier(pdu.carrier)) for pdu in pdus
        )


def build_field_request(setup: DecodingSetup) -> FieldRequest:
    """Return the fields of the adapters and of the layers below."""
    return FieldRequest(
        _CARRIER_FIELDS,
        {
            protocol: tuple(
                name for name in fields if name not in _CARRIER_FIELDS
            )
            for protocol, fields in setup.rules.list_fields().items()
        },
    )


def read_carrier(values: FieldValues) -> PDUCarrier:
    """Give the fields of the lower layers the names of the domain model."""

    def get(name: str) -> str | None:
        return values.get(name, (None,))[0]

    def get_number(name: str) -> int | None:
        text = get(name)
        return None if text is None else int(text, 0)

    transport = next(
        (name for name in _TRANSPORTS if f"{name}.srcport" in values),
        Transport.NONE,
    )
    length, captured = get_number(_LENGTH), get_number(_CAPTURED_LENGTH)
    return PDUCarrier(
        ts=int(Decimal(get(_TIME) or "0").scaleb(9)),
        capture_point=get_number(_INTERFACE),
        src_ip=get("ip.src") or get("ipv6.src"),
        dst_ip=get("ip.dst") or get("ipv6.dst"),
        src_port=get_number(f"{transport}.srcport"),
        dst_port=get_number(f"{transport}.dstport"),
        transport=transport,
        is_truncated=(
            length is not None and captured is not None and captured < length
        ),
        is_retransmission=any(name in values for name in _RETRANSMISSIONS),
    )
