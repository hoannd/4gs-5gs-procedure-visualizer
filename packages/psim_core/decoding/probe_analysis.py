"""Make the Probe report from the frames of a trace (C.3.2, C.3.6, E.5.1)."""

from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from typing import Final, NamedTuple

from psim_core.decoding.nas_contexts import NASContexts
from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.model.key_log import SecretLabels
from psim_core.model.probe_rules import ProbeRules, TLSRules, TLSVersionRule
from psim_core.model.run_records import (
    TLSActivity,
    TLSConnectionReport,
    TLSReason,
    TLSState,
)
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.trace_reports import (
    ProbeReport,
    ProtocolReport,
    Transport,
    UnknownPortReport,
)

# A longer silence on a connection starts a new activity (1 s).
_PAUSE: Final = 1_000_000_000

type _Values = Mapping[str, tuple[str, ...]]
type _ConnectionKey = tuple[Transport, int | frozenset[Endpoint]]


def build_probe_report(
    inputs: ProbeInputs,
    rules: ProbeRules,
    frames: Iterable[ProbeFrame],
    secrets: SecretLabels,
) -> ProbeReport:
    """Read all frames once and return the report.

    Args:
        inputs: The trace, the keys and the versions.
        rules: The fields of the frames and what they mean.
        frames: The frames, as the decoder reads them with the key logs.
        secrets: What the key logs have. Without a key log, it is empty.
    """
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
        tls=tuple(_list_tls(connections.values(), rules.tls, secrets)),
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
        # The ends that sent data, and those whose messages are readable.
        self._data_senders: set[Endpoint] = set()
        self._readable_senders: set[Endpoint] = set()
        self.activity: list[TLSActivity] = []
        self.has_client_hello = False
        self.client_random: str | None = None
        self.server_name: str | None = None
        self.tls_version: TLSVersionRule | None = None

    @property
    def has_start(self) -> bool:
        """Tell whether the trace has the first packet."""
        return self._opened_by is not None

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
                self._readable_senders.add(frame.source)
                self.frames[protocol.name] += 1
                self.messages[protocol.name] += len(values)
        self._add_tls(frame, rules.tls)

    @property
    def has_unread_side(self) -> bool:
        """Tell whether one end sent data, and none of it is readable."""
        return not self._data_senders <= self._readable_senders

    def _add_tls(self, frame: ProbeFrame, rules: TLSRules) -> None:
        fields = frame.fields
        records = fields.get(rules.record_field, ())
        protected = fields.get(rules.protected_field, ())
        self.has_tls |= bool(records or protected)
        # A record that the decoder opened has both fields.
        if rules.data_record in records or len(protected) > len(records):
            self._data_senders.add(frame.source)
            self._add_activity(frame.ts)
        messages = fields.get(rules.handshake_field, ())
        if rules.client_hello in messages:
            self.has_client_hello = True
            self.client_random = self.client_random or _get_first(
                fields, rules.random_field
            )
            self.server_name = self.server_name or _get_first(
                fields, rules.server_name_field
            )
        if rules.server_hello in messages:
            self.tls_version = self.tls_version or _find_version(fields, rules)

    def _add_activity(self, ts: int) -> None:
        last = self.activity[-1] if self.activity else None
        if last is None or ts - last.last_ts > _PAUSE:
            self.activity.append(TLSActivity(first_ts=ts, last_ts=ts, frames=1))
            return
        # The frames of two capture points can be a little out of order.
        self.activity[-1] = TLSActivity(
            first_ts=min(last.first_ts, ts),
            last_ts=max(last.last_ts, ts),
            frames=last.frames + 1,
        )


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


def _get_first(fields: _Values, name: str) -> str | None:
    return next(iter(fields.get(name, ())), None)


def _find_version(fields: _Values, rules: TLSRules) -> TLSVersionRule | None:
    values = (_get_first(fields, name) for name in rules.version_fields)
    value = next(filter(None, values), None)
    return next((v for v in rules.versions if v.value == value), None)


class _TLSResult(NamedTuple):
    state: TLSState
    reason: TLSReason | None = None


def _list_tls(
    connections: Iterable[_Connection],
    rules: TLSRules,
    secrets: SecretLabels,
) -> Iterator[TLSConnectionReport]:
    for connection in connections:
        if connection.stream is None:
            continue
        if connection.has_tls:
            result = _judge_tls(connection, secrets)
        elif connection.messages:
            result = _TLSResult(TLSState.CLEARTEXT)
        else:
            continue
        report = TLSConnectionReport(
            stream=connection.stream,
            client=str(connection.client),
            server=str(connection.server),
            state=result.state,
        )
        version = connection.tls_version
        optional = {
            "sni": connection.server_name,
            "version": None if version is None else version.name,
            "reason": result.reason,
            "interface": rules.interface if connection.has_tls else None,
            "activity": tuple(connection.activity) or None,
        }
        # A field of the contract without a value must stay out.
        yield report.model_copy(
            update={k: v for k, v in optional.items() if v is not None}
        )


def _judge_tls(connection: _Connection, secrets: SecretLabels) -> _TLSResult:
    """Say whether the connection is readable, and if not, why.

    A secret alone is no proof: only a message that the decoder read is one.
    Each direction of TLS 1.3 has its own secret, so both must be readable.
    """
    if connection.messages and not connection.has_unread_side:
        return _TLSResult(TLSState.DECRYPTED)
    if not connection.has_client_hello:
        return _TLSResult(
            TLSState.NO_HANDSHAKE,
            TLSReason.NO_CLIENT_HELLO
            if connection.has_start
            else TLSReason.NO_HANDSHAKE,
        )
    known = secrets.get(connection.client_random or "", frozenset())
    if not _has_secrets(known, connection.tls_version):
        return _TLSResult(TLSState.NO_SECRET, TLSReason.NO_SECRET)
    if connection.has_unread_side:
        return _TLSResult(TLSState.FAILED, TLSReason.VERIFY_FAILED)
    # The connection ended before it had a message.
    return _TLSResult(TLSState.DECRYPTABLE)


def _has_secrets(known: frozenset[str], version: TLSVersionRule | None) -> bool:
    if version is None:
        return bool(known)
    return known.issuperset(version.secrets)
