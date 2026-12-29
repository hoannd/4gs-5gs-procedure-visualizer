"""Make the Probe report from the frames of a trace (C.3.2, C.3.6, E.5.1)."""

from collections import Counter
from collections.abc import Iterable, Iterator, Mapping

from psim_core.decoding.nas_contexts import NASContexts
from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.model.probe_rules import ProbeRules, TLSRules
from psim_core.model.run_records import TLSConnectionReport, TLSState
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.trace_reports import (
    ProbeReport,
    ProtocolReport,
    Transport,
    UnknownPortReport,
)

type _Values = Mapping[str, tuple[str, ...]]
type _ConnectionKey = tuple[Transport, int | frozenset[Endpoint]]


def build_probe_report(
    inputs: ProbeInputs, rules: ProbeRules, frames: Iterable[ProbeFrame]
) -> ProbeReport:
    """Read all frames once and return the report."""
    connections: dict[_ConnectionKey, _Connection] = {}
    nas = NASContexts(rules.nas)
    for frame in frames:
        key = (
            frame.transport,
            frozenset((frame.source, frame.destination))
            if frame.stream is None
            else frame.stream,
        )
        connection = connections.get(key)
        if connection is None:
            connection = connections[key] = _Connection(frame)
        connection.add(frame, rules)
        nas.add(frame)
    return ProbeReport(
        schema_version=1,
        inputs=inputs,
        protocols=tuple(_list_protocols(connections.values())),
        unknown_ports=tuple(_list_unknown_ports(connections.values())),
        nas=nas.build_reports(),
        nas_without_context=nas.without_context,
        tls=tuple(_list_tls(connections.values())),
    )


class _Connection:
    """What the frames between two endpoints show."""

    def __init__(self, first: ProbeFrame) -> None:
        self.transport = first.transport
        self.stream = first.stream
        self._first = first
        self._opened_by: ProbeFrame | None = None
        self.payload_frames = 0
        self.is_decoded = False
        self.frames: Counter[str] = Counter()
        self.messages: Counter[str] = Counter()
        self.has_tls = False
        self.has_client_hello = False
        self.server_name: str | None = None

    @property
    def server(self) -> Endpoint:
        """Return the end that waits for connections.

        Without the first packet, the end with the lower port is a good
        guess: a client normally gets a high port from its system.
        """
        if self._opened_by is not None:
            return self._opened_by.destination
        ends = (self._first.destination, self._first.source)
        return min(ends, key=lambda end: end.port)

    @property
    def client(self) -> Endpoint:
        ends = (self._first.source, self._first.destination)
        return ends[1] if ends[0] == self.server else ends[0]

    def add(self, frame: ProbeFrame, rules: ProbeRules) -> None:
        if frame.is_opening and self._opened_by is None:
            self._opened_by = frame
        self.payload_frames += frame.has_payload
        self.is_decoded |= frame.is_decoded
        for protocol in rules.signalling:
            values = frame.fields.get(protocol.count_field, ())
            if values:
                self.frames[protocol.name] += 1
                self.messages[protocol.name] += len(values)
        self._add_tls(frame.fields, rules.tls)

    def _add_tls(self, fields: _Values, rules: TLSRules) -> None:
        self.has_tls |= bool(fields.get(rules.record_field))
        if rules.client_hello in fields.get(rules.handshake_field, ()):
            self.has_client_hello = True
            names = fields.get(rules.server_name_field, ())
            self.server_name = self.server_name or next(iter(names), None)


def _list_protocols(
    connections: Iterable[_Connection],
) -> Iterator[ProtocolReport]:
    frames: Counter[tuple[str, Transport, int]] = Counter()
    messages: Counter[tuple[str, Transport, int]] = Counter()
    for connection in connections:
        for name in connection.frames:
            key = (name, connection.transport, connection.server.port)
            frames[key] += connection.frames[name]
            messages[key] += connection.messages[name]
    for key in sorted(frames):
        name, transport, port = key
        yield ProtocolReport(
            protocol=name,
            transport=transport,
            port=port,
            frames=frames[key],
            messages=messages[key],
        )


def _list_unknown_ports(
    connections: Iterable[_Connection],
) -> Iterator[UnknownPortReport]:
    frames: Counter[tuple[Transport, int]] = Counter()
    for connection in connections:
        if connection.payload_frames and not connection.is_decoded:
            key = (connection.transport, connection.server.port)
            frames[key] += connection.payload_frames
    for key in sorted(frames):
        transport, port = key
        yield UnknownPortReport(
            transport=transport, port=port, frames=frames[key]
        )


def _list_tls(
    connections: Iterable[_Connection],
) -> Iterator[TLSConnectionReport]:
    for connection in connections:
        if connection.stream is None:
            continue
        if connection.has_tls:
            # This version takes no key log, so no secret is known.
            state = (
                TLSState.NO_SECRET
                if connection.has_client_hello
                else TLSState.NO_HANDSHAKE
            )
        elif connection.messages:
            state = TLSState.CLEARTEXT
        else:
            continue
        report = TLSConnectionReport(
            stream=connection.stream,
            client=str(connection.client),
            server=str(connection.server),
            state=state,
        )
        name = connection.server_name
        yield report.model_copy(update={"sni": name}) if name else report
