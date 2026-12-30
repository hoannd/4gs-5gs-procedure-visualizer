"""Read the fields of the stage Probe with tshark."""

from collections.abc import Iterator, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final

from psim_adapters.wireshark.frame_transports import SCTP, TCP, UDP
from psim_adapters.wireshark.part_decoding import DecodingProcesses
from psim_adapters.wireshark.pcapng_writer import copy_transport
from psim_adapters.wireshark.probe_frame_reader import ProbeFrameReader
from psim_adapters.wireshark.probe_parts import read_parts
from psim_adapters.wireshark.trace_lanes import PartSizes, read_lanes
from psim_adapters.wireshark.trace_parts import split_trace
from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.trace_reports import Transport

# The numbers of the transports in an IP header.
_IP_PROTOCOLS: Final = {
    Transport.SCTP: SCTP,
    Transport.UDP: UDP,
    Transport.TCP: TCP,
}


class TsharkProbeFramesAdapter:
    """Adapter of ForDecodingProbeFrames."""

    def __init__(
        self,
        processes: DecodingProcesses,
        sizes: PartSizes = PartSizes(),  # noqa: B008 - it cannot change
    ) -> None:
        """Take the processes for the parts, and when to divide a trace."""
        self._processes = processes
        self._sizes = sizes

    def decode(
        self,
        trace: Path,
        rules: ProbeRules,
        more_fields: Sequence[str] = (),
        key_log: bytes | None = None,
        transport: Transport | None = None,
    ) -> Iterator[ProbeFrame]:
        """Return the frames that have a port number, in their order.

        tshark keeps a state for each frame, so its memory depends on the
        number of frames. For one transport it reads a smaller file, and
        without a transport it reads a large trace in parts.
        """
        reader = ProbeFrameReader(rules, tuple(more_fields), key_log)
        with self._processes.area.open_directory() as directory:
            if transport is not None:
                path = directory / "transport.pcapng"
                numbers = copy_transport(trace, path, _IP_PROTOCOLS[transport])
                for frame in reader.read(path, directory):
                    yield replace(frame, number=numbers[frame.number - 1])
                return
            parts = split_trace(
                trace, directory, read_lanes(trace, self._sizes)
            )
            frames = read_parts(reader, parts, self._processes)
            if frames is None:
                frames = reader.read(trace, directory)
            yield from frames
