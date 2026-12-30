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


class ClockSource(StrEnum):
    """How S1 got the clock offset of a capture point (C.2.2)."""

    # The other clocks are compared with this one.
    REFERENCE = "reference"
    DECLARED = "declared"
    ESTIMATED = "estimated"
    # No packet is common with another point, so the times stay as they are.
    UNKNOWN = "unknown"


class IngestedFile(Contract):
    """One uploaded file and its part of the merged trace."""

    name: str
    capture_point: str
    sha256: SHA256Hex
    # How far the clock is ahead. S1 took this from the time of each packet.
    clock_offset_ns: int
    # A report of release 0.1.0 has none of the next three fields.
    clock_source: ClockSource = ClockSource.UNKNOWN
    # Point with which an estimate compares, and the packets of both points.
    clock_compared_with: str | None = None
    common_packets: Count = 0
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


class ProbeReference(Contract):
    """Which files S2 wrote last for a trace.

    The names of the files are hashes of versions that only the worker knows.
    """

    probe_key: ConfigRev
    draft_key: ConfigRev
