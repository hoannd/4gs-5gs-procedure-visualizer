"""Make the Probe report from the frames of a trace (C.3.2, C.3.6, E.5.1)."""

from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass

from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.model.probe_rules import NASRules, ProbeRules, TLSRules
from psim_core.model.run_records import (
    AlgorithmSource,
    NASContextReport,
    TLSConnectionReport,
    TLSState,
)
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
    nas = _NASContexts(rules.nas)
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


@dataclass(slots=True)
class _NASContext:
    """A context starts at a Security Mode Command (C.3.2)."""

    rules: NASRules
    ue_ref: str
    ciphering: str
    integrity: str
    first_frame: int
    last_frame: int
    ciphered: int = 0


class _NASContexts:
    """Follow the NAS messages of each UE on its signalling connection.

    The IDs of a UE are the temporary link of C.3.2. The stage Correlate
    makes the real one later.
    """

    def __init__(self, rules: tuple[NASRules, ...]) -> None:
        self._rules = rules
        self._contexts: list[_NASContext] = []
        self._current: dict[tuple[str, frozenset[str]], _NASContext] = {}
        self.without_context = 0

    def add(self, frame: ProbeFrame) -> None:
        for rules in self._rules:
            headers = frame.fields.get(rules.header_field)
            if headers:
                self._add_messages(frame, rules, headers)

    def _add_messages(
        self, frame: ProbeFrame, rules: NASRules, headers: tuple[str, ...]
    ) -> None:
        context = None
        ue_ref = _find_ue(frame.fields, rules)
        if ue_ref is not None:
            # Two network functions can give the same IDs to two UEs.
            nodes = frozenset((frame.source.address, frame.destination.address))
            key = (ue_ref, nodes)
            opened = _open_context(frame, rules, ue_ref)
            if opened is not None:
                self._contexts.append(opened)
                self._current[key] = opened
            context = self._current.get(key)
        ciphered = sum(header in rules.ciphered_headers for header in headers)
        if context is None:
            self.without_context += ciphered
            return
        context.last_frame = frame.number
        context.ciphered += ciphered

    def build_reports(self) -> tuple[NASContextReport, ...]:
        return tuple(
            NASContextReport(
                context=f"nas-{number:04d}",
                ue_ref=context.ue_ref,
                rat=context.rules.rat,
                ciphering=context.ciphering,
                integrity=context.integrity,
                source=AlgorithmSource.SMC,
                first_frame=context.first_frame,
                last_frame=context.last_frame,
                deciphered=0,
                ciphered=context.ciphered,
            )
            for number, context in enumerate(self._contexts, start=1)
        )


def _find_ue(fields: _Values, rules: NASRules) -> str | None:
    """Return the IDs of the UE, or None when the frame is not clear.

    A frame can hold messages of two UEs. The fields do not say which value
    belongs to which message, so this version does not guess.
    """
    ids = [set(fields.get(name, ())) for name in rules.ue_id_fields]
    if any(len(values) != 1 for values in ids):
        return None
    return f"{rules.ue_ref_prefix}:{'/'.join(values.pop() for values in ids)}"


def _open_context(
    frame: ProbeFrame, rules: NASRules, ue_ref: str
) -> _NASContext | None:
    types = frame.fields.get(rules.message_type_field, ())
    ciphering = frame.fields.get(rules.ciphering_field, ())
    integrity = frame.fields.get(rules.integrity_field, ())
    if rules.security_mode_command not in types or not (
        ciphering and integrity
    ):
        return None
    return _NASContext(
        rules=rules,
        ue_ref=ue_ref,
        ciphering=f"{rules.ciphering_prefix}{ciphering[0]}",
        integrity=f"{rules.integrity_prefix}{integrity[0]}",
        first_frame=frame.number,
        last_frame=frame.number,
    )
