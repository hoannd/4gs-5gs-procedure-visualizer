"""Read the fields of the stage Probe with tshark."""

from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Final

from psim_adapters.wireshark.programs import open_program
from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.model.errors import ToolError
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.trace_reports import Transport

_SEPARATOR: Final = "\t"
_AGGREGATOR: Final = "\x1f"

_PROTOCOLS: Final = "frame.protocols"
# The dissector names of the network and transport layers, not of a
# signalling protocol. The names of those come with the rules.
_NETWORKS: Final = ("ip", "ipv6")
_ERROR_MESSAGES: Final = frozenset({"icmp", "icmpv6"})
# The dissector of bytes that no other dissector wants.
_UNKNOWN_DATA: Final = "data"
_FIELDS: Final = (
    "frame.number",
    _PROTOCOLS,
    *(f"{name}.{end}" for name in _NETWORKS for end in ("src", "dst")),
    *(f"{name}.{end}" for name in Transport for end in ("srcport", "dstport")),
    "tcp.stream",
    "tcp.len",
    "tcp.flags.syn",
    "tcp.flags.ack",
    "sctp.chunk_type",
)
_CHUNK_DATA: Final = "0"
_CHUNK_INIT: Final = "1"
_TRUE: Final = "True"
_FALSE: Final = "False"

type _Row = dict[str, tuple[str, ...]]


class TsharkProbeFramesAdapter:
    """Adapter of ForDecodingProbeFrames."""

    def decode(self, trace: Path, rules: ProbeRules) -> Iterator[ProbeFrame]:
        """Return the frames that have a port number, in their order."""
        fields = tuple(dict.fromkeys((*_FIELDS, *rules.list_fields())))
        with open_program(_build_command(trace, rules, fields)) as lines:
            for line in lines:
                frame = _parse_frame(_parse_row(line, fields), rules)
                if frame is not None:
                    yield frame


def _build_command(
    trace: Path, rules: ProbeRules, fields: Sequence[str]
) -> list[str]:
    command = ["tshark", "-n", "-2", "-r", str(trace.resolve())]
    for name, value in rules.preferences.items():
        command += ["-o", f"{name}:{value}"]
    command += ["-T", "fields", "-E", "occurrence=a"]
    command += ["-E", "separator=/t", "-E", f"aggregator={_AGGREGATOR}"]
    for field in fields:
        command += ["-e", field]
    return command


def _parse_row(line: str, fields: Sequence[str]) -> _Row:
    values = line.removesuffix("\n").split(_SEPARATOR)
    if len(values) != len(fields):
        raise ToolError("a line of tshark has a wrong number of fields")
    return {
        field: tuple(value.split(_AGGREGATOR))
        for field, value in zip(fields, values, strict=True)
        if value
    }


def _parse_frame(row: _Row, rules: ProbeRules) -> ProbeFrame | None:
    """Return the frame, or None when it has no port of its own."""
    # tshark shows the layers as one text, such as `eth:ethertype:ip:udp`.
    layers = row.get(_PROTOCOLS, ("",))[0].split(":")
    names = {str(name): name for name in Transport}
    position = next((i for i, name in enumerate(layers) if name in names), None)
    # An ICMP error repeats the packet that failed. It is no traffic.
    if position is None or _ERROR_MESSAGES.intersection(layers[:position]):
        return None
    transport = names[layers[position]]
    ends = _find_endpoints(row, layers[:position], transport)
    if ends is None:
        return None
    is_opening, has_payload = _read_state(row, transport)
    streams = row.get("tcp.stream") if transport is Transport.TCP else None
    return ProbeFrame(
        number=int(row["frame.number"][0]),
        transport=transport,
        source=ends[0],
        destination=ends[1],
        stream=int(streams[0]) if streams else None,
        is_opening=is_opening,
        has_payload=has_payload,
        is_decoded=bool(set(layers[position + 1 :]) - {_UNKNOWN_DATA}),
        fields={name: row[name] for name in rules.list_fields() if name in row},
    )


def _read_state(row: _Row, transport: Transport) -> tuple[bool, bool]:
    """Return whether the frame opens a connection and has a payload."""
    match transport:
        case Transport.TCP:
            is_first = (row.get("tcp.flags.syn"), row.get("tcp.flags.ack"))
            return is_first == ((_TRUE,), (_FALSE,)), (
                row.get("tcp.len") != ("0",)
            )
        case Transport.SCTP:
            chunks = row.get("sctp.chunk_type", ())
            return _CHUNK_INIT in chunks, _CHUNK_DATA in chunks
        case Transport.UDP:
            return False, True


def _find_endpoints(
    row: _Row, outer_layers: Sequence[str], transport: Transport
) -> tuple[Endpoint, Endpoint] | None:
    # In a tunnel, the last network layer before the ports is the right one.
    network = next(
        (name for name in reversed(outer_layers) if name in _NETWORKS), None
    )
    if network is None:
        return None
    index = outer_layers.count(network) - 1
    try:
        source, destination = (
            Endpoint(
                row[f"{network}.{address}"][index],
                int(row[f"{transport}.{port}"][0]),
            )
            for address, port in (("src", "srcport"), ("dst", "dstport"))
        )
    except KeyError, IndexError:
        # A damaged header has no address or no port.
        return None
    return source, destination
