"""Reports about a trace that S1 and S2 write before a manifest exists."""

from enum import StrEnum
from typing import Annotated

from pydantic import Field

from psim_core.model.contract import (
    Contract,
    Count,
    FirstVersion,
    NonEmptyTuple,
)
from psim_core.model.identifiers import ConfigRev, SHA256Hex, TraceId
from psim_core.model.run_records import NASContextReport, TLSConnectionReport
from psim_core.model.stage_inputs import ProbeInputs

PortNumber = Annotated[int, Field(ge=0, le=65535)]


class Transport(StrEnum):
    """Protocol that has the port numbers."""

    SCTP = "sctp"
    UDP = "udp"
    TCP = "tcp"


class IngestedFile(Contract):
    """One uploaded file and its part of the merged trace."""

    name: str
    capture_point: str
    sha256: SHA256Hex
    clock_offset_ns: int
    # The numbers that the interfaces of the file have in the merged trace.
    interface_ids: tuple[Count, ...]
    packets: Count
    kept_packets: Count
    # Kept packets that the capture program did not store in full.
    cut_packets: Count


class IngestReport(Contract):
    """The file `ingest-report.json`: result of S1."""

    schema_version: FirstVersion
    trace_id: TraceId
    ingest_key: ConfigRev
    user_plane_filter: str
    files: NonEmptyTuple[IngestedFile]


class ProtocolReport(Contract):
    """A signalling protocol on one port of the network functions."""

    protocol: str
    transport: Transport
    port: PortNumber
    frames: Count
    messages: Count


class UnknownPortReport(Contract):
    """A port with data that no dissector reads (table E5-2)."""

    transport: Transport
    port: PortNumber
    frames: Count


class ProbeReport(Contract):
    """The file `probe-report.json`: result of S2."""

    schema_version: FirstVersion
    inputs: ProbeInputs
    protocols: tuple[ProtocolReport, ...]
    unknown_ports: tuple[UnknownPortReport, ...]
    nas: tuple[NASContextReport, ...]
    # Ciphered NAS messages for which the trace shows no algorithm.
    nas_without_context: Count
    tls: tuple[TLSConnectionReport, ...]
