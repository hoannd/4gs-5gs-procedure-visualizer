"""Read the frames of one file for the stages S2 and S3 with tshark."""

import json
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryFile
from typing import Final

from psim_adapters.wireshark.pdml_reader import read_trees
from psim_adapters.wireshark.programs import KEY_LOG_FILE, PROFILE_NAME
from psim_adapters.wireshark.tshark_fields import FieldRow, read_field_rows
from psim_core.decoding.dissection_tree import DissectionNode
from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.trace_reports import Transport

_PROTOCOLS: Final = "frame.protocols"
_TIME: Final = "frame.time_epoch"
# The dissector names of the network and transport layers, not of a
# signalling protocol. The names of those come with the rules.
_NETWORKS: Final = ("ip", "ipv6")
_ERROR_MESSAGES: Final = frozenset({"icmp", "icmpv6"})
# The dissector of bytes that no other dissector wants.
_UNKNOWN_DATA: Final = "data"
_FIELDS: Final = (
    "frame.number",
    _TIME,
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


@dataclass(frozen=True, slots=True)
class RowLayers:
    """The layers of a row, down to its first transport."""

    transport: Transport
    outer: tuple[str, ...]
    inner: tuple[str, ...]

    @property
    def is_error(self) -> bool:
        """Tell whether the transport is in a packet that an error repeats."""
        return not _ERROR_MESSAGES.isdisjoint(self.outer)


@dataclass(frozen=True, slots=True)
class ProbeFrameReader:
    """What tshark needs to read a file for S2 or S3."""

    rules: ProbeRules
    more_fields: tuple[str, ...]
    key_log: bytes | None

    def read(
        self,
        trace: Path,
        directory: Path,
        watch: Callable[[FieldRow], None] = lambda _: None,
    ) -> Iterator[ProbeFrame]:
        """Return the frames that have a port number, in their order.

        Args:
            trace: The file to read.
            directory: Where a temporary file of the size of the trace fits.
            watch: Gets the row of each frame, before the first result.

        Raises:
            ToolError: tshark failed, or it does not know a field.
        """
        wanted = tuple(
            dict.fromkeys((*self.rules.list_fields(), *self.more_fields))
        )
        fields = tuple(dict.fromkeys((*_FIELDS, *wanted)))
        options = ["-C", PROFILE_NAME]
        for name, value in self.rules.preferences.items():
            options += ["-o", f"{name}:{value}"]
        profile = {} if self.key_log is None else {KEY_LOG_FILE: self.key_log}
        unclear: set[int] = set()
        # The rows wait in a file, because the second pass can only start
        # when the first one has found all frames for it.
        with TemporaryFile("w+", encoding="utf-8", dir=directory) as rows:
            for row in read_field_rows(trace, fields, options, profile=profile):
                watch(row)
                frame = _parse_frame(row, wanted)
                if frame is None:
                    continue
                if _needs_messages(row, self.rules):
                    unclear.add(frame.number)
                rows.write(f"{json.dumps(row)}\n")
            rows.seek(0)
            trees = (
                dict(
                    _read_messages(trace, unclear, options, self.rules, profile)
                )
                if unclear
                else {}
            )
            for line in rows:
                row = {k: tuple(v) for k, v in json.loads(line).items()}
                frame = _parse_frame(row, wanted)
                if frame is not None:
                    yield replace(frame, messages=trees.get(frame.number, ()))


def find_layers(row: FieldRow) -> RowLayers | None:
    """Return the layers around the first transport, or None without one."""
    # tshark shows the layers as one text, such as `eth:ethertype:ip:udp`.
    layers = tuple(row.get(_PROTOCOLS, ("",))[0].split(":"))
    names = {str(name): name for name in Transport}
    position = next((i for i, name in enumerate(layers) if name in names), None)
    if position is None:
        return None
    return RowLayers(
        names[layers[position]], layers[:position], layers[position + 1 :]
    )


def _needs_messages(row: FieldRow, rules: ProbeRules) -> bool:
    """Tell whether the row mixes messages that must stay apart.

    Nobody can see from such a row whose NAS message it is, or whether a
    Security Mode Command is below a header that says "ciphered".
    """
    return any(
        any(len(set(row.get(name, ()))) > 1 for name in nas.ue_id_fields)
        or (
            nas.security_mode_command in row.get(nas.message_type_field, ())
            and not set(nas.ciphered_headers).isdisjoint(row[nas.header_field])
        )
        for nas in rules.nas
        if nas.header_field in row
    )


def _read_messages(
    trace: Path,
    frames: set[int],
    options: Sequence[str],
    rules: ProbeRules,
    profile: Mapping[str, bytes],
) -> Iterator[tuple[int, tuple[Mapping[str, tuple[str, ...]], ...]]]:
    """Return the values by signalling message for some frames."""
    names = frozenset(rules.list_fields())
    pdu_names = frozenset(name for nas in rules.nas for name in nas.pdu_fields)
    for number, layers in read_trees(trace, frames, profile, options):
        # Each signalling message is a layer of its own.
        messages = [
            _collect_values(layer, names, pdu_names) for layer in layers
        ]
        yield number, tuple(filter(None, messages))


def _collect_values(
    layer: DissectionNode, names: frozenset[str], pdu_names: frozenset[str]
) -> dict[str, tuple[str, ...]]:
    values: dict[str, tuple[str, ...]] = {}
    waiting = [layer]
    while waiting:
        node = waiting.pop()
        waiting.extend(reversed(node.children))
        if node.field in names and node.value is not None:
            # A tree has a colon between two bytes, and a row has none.
            value = (
                node.value.replace(":", "")
                if node.field in pdu_names
                else node.value
            )
            values[node.field] = (*values.get(node.field, ()), value)
    return values


def _parse_frame(row: FieldRow, wanted: Sequence[str]) -> ProbeFrame | None:
    """Return the frame, or None when it has no port of its own."""
    layers = find_layers(row)
    # An ICMP error repeats the packet that failed. It is no traffic.
    if layers is None or layers.is_error:
        return None
    transport = layers.transport
    ends = find_endpoints(row, layers)
    if ends is None:
        return None
    is_opening, has_payload = _read_state(row, transport)
    streams = row.get("tcp.stream") if transport is Transport.TCP else None
    return ProbeFrame(
        number=int(row["frame.number"][0]),
        ts=int(Decimal(row[_TIME][0]).scaleb(9)),
        transport=transport,
        source=ends[0],
        destination=ends[1],
        stream=int(streams[0]) if streams else None,
        is_opening=is_opening,
        has_payload=has_payload,
        is_decoded=bool(set(layers.inner) - {_UNKNOWN_DATA}),
        fields={name: row[name] for name in wanted if name in row},
    )


def _read_state(row: FieldRow, transport: Transport) -> tuple[bool, bool]:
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


def find_endpoints(
    row: FieldRow, layers: RowLayers
) -> tuple[Endpoint, Endpoint] | None:
    """Return the source and the destination of the first transport."""
    # In a tunnel, the last network layer before the ports is the right one.
    network = next(
        (name for name in reversed(layers.outer) if name in _NETWORKS), None
    )
    if network is None:
        return None
    index = layers.outer.count(network) - 1
    try:
        source, destination = (
            Endpoint(
                row[f"{network}.{address}"][index],
                int(row[f"{layers.transport}.{port}"][0]),
            )
            for address, port in (("src", "srcport"), ("dst", "dstport"))
        )
    except KeyError, IndexError:
        # A damaged header has no address or no port.
        return None
    return source, destination
