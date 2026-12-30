"""Make the Message Records of a trace from its PDUs (C.5.1 to C.5.5)."""

import re
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field, replace
from typing import Final

from psim_core.decoding.message_ends import (
    MessageEnds,
    MessageEndsFinder,
    PDUCarrier,
)
from psim_core.decoding.message_values import (
    MessageValues,
    get_first_value,
    join_first_values,
    normalize_value,
)
from psim_core.decoding.notifications import (
    AUTHORITY,
    CALLBACK,
    METHOD,
    PATH,
    RESPONSE_SUFFIX,
    UNKNOWN_SUFFIX,
    NotificationRules,
    build_operation_names,
)
from psim_core.decoding.raw_pdu import FieldValues, RawPDU
from psim_core.decoding.service_operations import ServiceOperationTable
from psim_core.model.message_record import (
    MessageFlag,
    MessageIdentifier,
    MessageRecord,
)
from psim_core.model.nas_notes import CipheredReason
from psim_core.model.protocol_adapter import (
    AdapterTransport,
    MessageMapping,
    MessageParts,
    ProtocolAdapter,
    TypedMessage,
)
from psim_core.model.vocabulary import (
    CipherState,
    DecodeQuality,
    MessageKind,
)

_UNKNOWN_NAME: Final = "Unknown message"
# A place between two words, such as in `UEContextRelease`.
_WORD_BREAK: Final = re.compile(
    r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])"
)
_VERSION: Final = "api_version"


@dataclass(frozen=True, slots=True)
class CarriedPDU:
    """A PDU and what the layers below say about it."""

    pdu: RawPDU
    carrier: PDUCarrier


@dataclass(frozen=True, slots=True)
class _Identity:
    """What the adapter says about the type of a message."""

    message: TypedMessage
    code: str | None
    parameters: Mapping[str, str] = field(default_factory=dict)
    attributes: Mapping[str, str] = field(default_factory=dict)
    # The address of a notification.
    addresses: tuple[MessageIdentifier, ...] = ()
    # Without its method, its path or its request, a message has no operation.
    is_complete: bool = True
    # The reason is a header that the trace does not give.
    is_header_lost: bool = False


@dataclass(frozen=True, slots=True)
class _Request:
    """A request that waits for its response."""

    identity: _Identity
    sender: str | None


@dataclass(slots=True)
class _OpenMessage:
    """A message whose last part has not come yet."""

    start: CarriedPDU
    fields: dict[str, tuple[str, ...]]
    identity: _Identity
    ends: MessageEnds
    quality: DecodeQuality
    is_malformed: bool
    has_lost_header: bool = False
    has_unknown_element: bool = False
    # Bytes of all parts, or None when one is not known.
    length: int | None = None
    body: RawPDU | None = None


@dataclass(frozen=True, slots=True)
class _Context:
    """What a PDU gives to the PDUs inside it."""

    # Message key of the record. None when the PDU has no record.
    key: tuple[int, int] | None
    ends: MessageEnds
    # None when the message does not forward messages of a UE.
    is_uplink: bool | None
    # The message in parts around the PDU, which can say what the PDU is.
    message: _OpenMessage | None = None


class MessageRecordBuilder:
    """Use the adapters on the PDUs of one trace, once."""

    def __init__(
        self, adapters: Iterable[ProtocolAdapter], ends: MessageEndsFinder
    ) -> None:
        """Take the adapters of all protocols, and the nodes of the trace."""
        self._adapters = {adapter.detect: adapter for adapter in adapters}
        self._ends = ends
        self._operations = {
            name: ServiceOperationTable(adapter.message.operations)
            for name, adapter in self._adapters.items()
            if adapter.message.operations is not None
        }
        self._notifications = {
            name: NotificationRules(adapter.message.notifications)
            for name, adapter in self._adapters.items()
            if adapter.message.notifications is not None
        }
        # The names of nested PDUs, by the protocol around and that inside.
        self._elements = {
            (name, nested.adapter): nested.elements
            for name, adapter in self._adapters.items()
            for nested in adapter.nested
            if nested.elements is not None
        }
        # The PDUs of the current frame, by their sub index.
        self._contexts: dict[int, _Context] = {}
        # The messages that wait for a part, by transaction and sender.
        self._open: dict[tuple[str, str, str | None], _OpenMessage] = {}
        # The requests that wait for their response, by transaction.
        self._requests: dict[tuple[str, str], _Request] = {}

    def build(self, pdus: Iterable[CarriedPDU]) -> Iterator[MessageRecord]:
        """Return a record for each message.

        A message with several parts comes after its last part. So the
        records do not have the order of their message keys.

        Args:
            pdus: All PDUs, in the order of their message keys.
        """
        frame = 0
        for item in pdus:
            if item.pdu.frame != frame:
                frame = item.pdu.frame
                self._contexts = {}
            adapter = self._adapters.get(item.pdu.protocol)
            if adapter is None:
                yield self._build_unknown(item)
            elif adapter.message.parts is None:
                yield self._build_whole(item, adapter)
            else:
                yield from self._add_part(item, adapter, adapter.message.parts)
        # The trace ended before these messages.
        for (protocol, _, _), message in self._open.items():
            yield self._build_joined(
                message, self._adapters[protocol], is_complete=False
            )

    def _build_whole(
        self, item: CarriedPDU, adapter: ProtocolAdapter
    ) -> MessageRecord:
        pdu = item.pdu
        fields = {**pdu.carrier, **pdu.fields}
        identity = _identify(pdu, fields, adapter)
        parent, ends, is_uplink = self._find_place(item)
        if not identity.is_complete:
            identity = self._name_element(identity, adapter, parent)
        if parent is None or is_uplink is None:
            is_uplink = _find_direction(adapter, identity.code)
        self._contexts[pdu.sub] = _Context(
            (pdu.frame, pdu.sub), ends, is_uplink
        )
        attributes = {}
        if parent is not None and parent.is_uplink is not None:
            attributes["direction"] = (
                "uplink" if parent.is_uplink else "downlink"
            )
        return _build_record(
            item,
            adapter,
            identity,
            MessageValues(
                adapter, fields, item.carrier, ends, identity.message.kind
            ),
            parent=parent,
            attributes=attributes,
            quality=pdu.decode_quality,
            length=pdu.length,
            flags={
                MessageFlag.MALFORMED: pdu.is_malformed,
                MessageFlag.UNKNOWN_IE: pdu.has_unknown_element,
            },
        )

    def _name_element(
        self,
        identity: _Identity,
        adapter: ProtocolAdapter,
        parent: _Context | None,
    ) -> _Identity:
        """Let the message around a PDU say which element the PDU is."""
        if parent is None or parent.message is None:
            return identity
        outer = parent.message
        elements = self._elements.get(
            (outer.start.pdu.protocol, adapter.adapter)
        )
        if elements is None:
            return identity
        codes = {
            match[1]
            for value in outer.fields.get(elements.field, ())
            if (match := re.search(elements.pattern, value))
        }
        # With several elements in one body, nobody knows which one this is.
        if len(codes) != 1:
            return identity
        (code,) = codes
        name = elements.names.get(code)
        return replace(
            identity,
            code=code,
            message=identity.message.model_copy(
                update={} if name is None else {"name": name}
            ),
        )

    def _build_unknown(self, item: CarriedPDU) -> MessageRecord:
        """Return a record for a protocol without an adapter."""
        name = item.pdu.protocol
        return self._build_whole(
            item,
            ProtocolAdapter(
                adapter=name,
                transport=AdapterTransport.NESTED,
                detect=name,
                message=MessageMapping(
                    key=(name,), types={name: _build_unknown_message(name)}
                ),
                ids={},
            ),
        )

    def _find_place(
        self, item: CarriedPDU
    ) -> tuple[_Context | None, MessageEnds, bool | None]:
        """Return the message around a PDU, its two ends and its direction."""
        pdu = item.pdu
        parent = (
            None if pdu.parent_sub is None else self._contexts[pdu.parent_sub]
        )
        if parent is None:
            return None, self._ends.find(item.carrier), None
        if parent.is_uplink is None:
            # The two nodes talk about the UE, so they stay the two ends.
            return parent, parent.ends, None
        return (
            parent,
            self._ends.move_to_ue(parent.ends, is_uplink=parent.is_uplink),
            parent.is_uplink,
        )

    def _add_part(
        self, item: CarriedPDU, adapter: ProtocolAdapter, parts: MessageParts
    ) -> Iterator[MessageRecord]:
        pdu = item.pdu
        fields = {**pdu.carrier, **pdu.fields}
        transaction = join_first_values(fields, adapter.txn or ())
        if transaction is None:
            transaction = f"{pdu.frame}.{pdu.sub}"
        place = (pdu.protocol, transaction, item.carrier.sender)
        message = self._open.get(place)
        part = get_first_value(fields, parts.field)
        if part in parts.start and message is None:
            message = self._start_message(item, adapter, fields, transaction)
            self._open[place] = message
        elif message is not None and part in {*parts.start, *parts.body}:
            _join_part(message, pdu, is_body=part in parts.body)
        self._contexts[pdu.sub] = _build_part_context(
            message, self._ends.find(item.carrier)
        )
        if (
            message is not None
            and part in {*parts.start, *parts.body}
            and get_first_value(pdu.fields, parts.last) == "1"
        ):
            del self._open[place]
            yield self._build_joined(message, adapter)

    def _start_message(
        self,
        item: CarriedPDU,
        adapter: ProtocolAdapter,
        fields: dict[str, tuple[str, ...]],
        transaction: str,
    ) -> _OpenMessage:
        pdu = item.pdu
        table = self._operations.get(pdu.protocol)
        identity = (
            _identify(pdu, fields, adapter)
            if table is None
            else self._identify_operation(
                item, fields, adapter, table, (pdu.protocol, transaction)
            )
        )
        return _OpenMessage(
            start=item,
            fields=fields,
            identity=identity,
            ends=self._ends.find(item.carrier),
            quality=(
                pdu.decode_quality
                if identity.is_complete
                else DecodeQuality.PARTIAL
            ),
            is_malformed=pdu.is_malformed,
            has_lost_header=_has_lost_header(adapter, fields),
            has_unknown_element=pdu.has_unknown_element,
            length=pdu.length,
        )

    def _identify_operation(
        self,
        item: CarriedPDU,
        fields: FieldValues,
        adapter: ProtocolAdapter,
        table: ServiceOperationTable,
        place: tuple[str, str],
    ) -> _Identity:
        """Name a request by its path, and a response by its request."""
        method, path, status = (
            fields.get(name, (None,))[0] for name in adapter.message.key
        )
        sender = item.carrier.sender
        request = self._requests.get(place)
        # The other end answers, also when the status is lost.
        if status is not None or (
            request is not None and request.sender != sender
        ):
            self._requests.pop(place, None)
            return _identify_response(
                adapter, request.identity if request else None, status
            )
        if method is None or path is None:
            identity = replace(
                _identify_keyless(adapter),
                attributes={
                    name: value
                    for name, value in ((METHOD, method), (PATH, path))
                    if value is not None
                },
            )
        else:
            identity = _identify_request(
                adapter,
                table,
                self._notifications.get(item.pdu.protocol),
                fields,
                (method, path),
            )
        self._requests[place] = _Request(identity, sender)
        return identity

    def _build_joined(
        self,
        message: _OpenMessage,
        adapter: ProtocolAdapter,
        *,
        is_complete: bool = True,
    ) -> MessageRecord:
        identity = message.identity
        rules = self._notifications.get(message.start.pdu.protocol)
        if rules is not None and identity.message.kind is MessageKind.REQUEST:
            identity = replace(
                identity,
                addresses=(
                    *identity.addresses,
                    *rules.list_given_addresses(
                        identity.message.type.partition(".")[2],
                        message.fields,
                    ),
                ),
            )
        return _build_record(
            message.start,
            adapter,
            identity,
            MessageValues(
                adapter,
                message.fields,
                message.start.carrier,
                message.ends,
                identity.message.kind,
            ),
            parent=None,
            attributes=identity.attributes,
            quality=(
                DecodeQuality.PARTIAL
                if _is_body_unread(message, adapter)
                else message.quality
            ),
            length=message.length,
            flags={
                MessageFlag.MALFORMED: message.is_malformed,
                MessageFlag.UNREASSEMBLED: not is_complete,
                MessageFlag.HPACK_MISSING: (
                    message.has_lost_header or identity.is_header_lost
                ),
                MessageFlag.UNKNOWN_IE: message.has_unknown_element,
            },
            body=message.body,
        )


def _has_lost_header(adapter: ProtocolAdapter, fields: FieldValues) -> bool:
    lost = adapter.message.lost
    return lost is not None and lost.value in fields.get(lost.field, ())


def _is_body_unread(message: _OpenMessage, adapter: ProtocolAdapter) -> bool:
    """Tell whether the message has a body that the decoder did not read.

    The type of a body is in a header, so this can happen when one is lost.
    """
    lost = adapter.message.lost
    return (
        lost is not None
        and message.has_lost_header
        and message.body is not None
        and lost.body_field not in message.fields
    )


def _join_part(message: _OpenMessage, pdu: RawPDU, *, is_body: bool) -> None:
    for name, values in pdu.fields.items():
        message.fields[name] = (*message.fields.get(name, ()), *values)
    if is_body:
        message.body = pdu
    if pdu.decode_quality is DecodeQuality.PARTIAL:
        message.quality = DecodeQuality.PARTIAL
    message.is_malformed |= pdu.is_malformed
    message.has_unknown_element |= pdu.has_unknown_element
    message.length = (
        None
        if message.length is None or pdu.length is None
        else message.length + pdu.length
    )


def _build_part_context(
    message: _OpenMessage | None, ends: MessageEnds
) -> _Context:
    # A PDU inside a body belongs to the message, not to one of its parts.
    if message is None:
        return _Context(None, ends, None)
    start = message.start.pdu
    return _Context((start.frame, start.sub), message.ends, None, message)


def _identify(
    pdu: RawPDU, fields: FieldValues, adapter: ProtocolAdapter
) -> _Identity:
    mapping = adapter.message
    if pdu.is_ciphered and mapping.ciphered is not None:
        return _Identity(mapping.ciphered, None)
    values = [
        value
        for name in mapping.key
        if (value := get_first_value(fields, name)) is not None
    ]
    code = ",".join(values) or None
    message = _find_rule(mapping, fields)
    if message is None and code is None:
        return _identify_keyless(adapter)
    if message is None and mapping.types is not None:
        message = mapping.types.get(code or "")
    return _Identity(message or _build_unknown_message(adapter.adapter), code)


def _find_rule(
    mapping: MessageMapping, fields: FieldValues
) -> TypedMessage | None:
    for rule in mapping.rules:
        if all(
            wanted in {normalize_value(value) for value in fields.get(name, ())}
            for name, wanted in rule.when.items()
        ):
            return rule.set
    return None


def _identify_keyless(adapter: ProtocolAdapter) -> _Identity:
    message = adapter.message.keyless
    return _Identity(
        message or _build_unknown_message(adapter.adapter),
        None,
        is_complete=False,
        is_header_lost=adapter.message.operations is not None,
    )


def _identify_request(
    adapter: ProtocolAdapter,
    table: ServiceOperationTable,
    notifications: NotificationRules | None,
    fields: FieldValues,
    target: tuple[str, str],
) -> _Identity:
    method, path = target
    attributes = {METHOD: method, PATH: path}
    if notifications is not None:
        authority = notifications.read_authority(fields)
        callback = notifications.read_header(fields)
        rule = notifications.find_by_header(callback)
        # The path of a notification can look like one of the table.
        if rule is not None:
            return _Identity(
                _build_request(adapter, rule.operation),
                method,
                addresses=notifications.list_used_addresses(
                    rule, authority, path
                ),
            )
        attributes |= {
            name: value
            for name, value in ((AUTHORITY, authority), (CALLBACK, callback))
            if value is not None
        }
    match = table.find(method, path)
    if match is None:
        return _Identity(
            _build_unknown_message(adapter.adapter, MessageKind.REQUEST),
            method,
            attributes=attributes,
            # The lost header can be the one that names a notification.
            is_complete=notifications is None
            or not _has_lost_header(adapter, fields),
        )
    operation = match.operation
    return _Identity(
        _build_request(adapter, operation.operation),
        f"{method} {operation.path}",
        {kind: match.parameters[kind] for kind in operation.ids},
        {_VERSION: match.api_version} if match.api_version else {},
    )


def _build_request(adapter: ProtocolAdapter, operation: str) -> TypedMessage:
    names = build_operation_names(adapter.adapter, operation)
    return TypedMessage(
        type=names["msg_type"],
        kind=MessageKind.REQUEST,
        name=names["msg_name"],
    )


def _identify_response(
    adapter: ProtocolAdapter, request: _Identity | None, status: str | None
) -> _Identity:
    is_accepted = adapter.cause is not None and status in adapter.cause.accept
    # Without a status, nobody knows whether it is a refusal.
    kind = (
        MessageKind.RESPONSE
        if is_accepted or status is None
        else MessageKind.REJECT
    )
    if request is None:
        return _Identity(
            _build_unknown_message(adapter.adapter, kind),
            status,
            is_complete=False,
        )
    name = request.message.type.partition(".")[2]
    return _Identity(
        TypedMessage(
            type=f"{request.message.type}{RESPONSE_SUFFIX}",
            kind=kind,
            name=f"{name} Response",
        ),
        status,
        # Without its request, nobody knows what the response answers.
        is_complete=request.is_complete and status is not None,
        is_header_lost=request.is_header_lost or status is None,
    )


def build_name(message_type: str) -> str:
    """Return the words of a standard name, such as `Attach Request`."""
    return _WORD_BREAK.sub(" ", message_type.rpartition(".")[2])


def _build_unknown_message(
    protocol: str, kind: MessageKind = MessageKind.INDICATION
) -> TypedMessage:
    return TypedMessage(
        type=f"{protocol}{UNKNOWN_SUFFIX}", kind=kind, name=_UNKNOWN_NAME
    )


def _find_direction(adapter: ProtocolAdapter, code: str | None) -> bool | None:
    """Tell whether the message carries something from the UE, or to it."""
    if adapter.direction is None or code is None:
        return None
    if code in adapter.direction.uplink:
        return True
    return False if code in adapter.direction.downlink else None


def _build_record(  # noqa: PLR0913 - the parts of one record
    item: CarriedPDU,
    adapter: ProtocolAdapter,
    identity: _Identity,
    values: MessageValues,
    *,
    parent: _Context | None,
    attributes: Mapping[str, str],
    quality: DecodeQuality,
    length: int | None,
    flags: Mapping[MessageFlag, bool],
    body: RawPDU | None = None,
) -> MessageRecord:
    pdu, carrier, ends = item.pdu, item.carrier, values.ends
    cause, cause_class = values.read_cause()
    found = {
        **flags,
        MessageFlag.TRUNCATED: carrier.is_truncated,
        MessageFlag.RETRANS: carrier.is_retransmission,
        MessageFlag.MULTI_UE: bool(identity.message.multi_ue),
    }
    optional: dict[str, int | CipheredReason] = {}
    if carrier.capture_point is not None:
        optional["capture_point"] = carrier.capture_point
    parent_frame, parent_sub = (parent and parent.key) or (pdu.frame, None)
    if parent_frame != pdu.frame:
        optional["parent_frame"] = parent_frame
    if body is not None:
        optional["body_sub"] = body.sub
    if length is not None:
        optional["len"] = length
    if pdu.cipher_reason is not None:
        optional["cipher_reason"] = pdu.cipher_reason
    record = MessageRecord(
        frame=pdu.frame,
        sub=pdu.sub,
        parent_sub=parent_sub,
        ts=carrier.ts,
        src_ip=carrier.src_ip,
        dst_ip=carrier.dst_ip,
        src_port=carrier.src_port,
        dst_port=carrier.dst_port,
        transport=carrier.transport,
        conn_id=carrier.connection,
        src_node=ends.source.name if ends.source else None,
        dst_node=ends.destination.name if ends.destination else None,
        interface=ends.interface,
        protocol=adapter.adapter,
        msg_type=identity.message.type,
        msg_name=identity.message.name or build_name(identity.message.type),
        msg_code=identity.code,
        kind=identity.message.kind,
        ids=tuple(
            dict.fromkeys(
                (
                    *values.list_identifiers(identity.parameters),
                    *identity.addresses,
                )
            )
        ),
        txn=values.read_transaction(),
        cause=cause,
        cause_class=cause_class,
        attrs={**attributes, **values.read_attributes()},
        cipher_state=(
            CipherState.CIPHERED if pdu.is_ciphered else CipherState.PLAIN
        ),
        decode_quality=quality,
        # In the order of the contract.
        flags=tuple(flag for flag in MessageFlag if found.get(flag)),
        body_frame=None if body is None else body.frame,
    )
    # A field of the contract without a value must stay out.
    return record.model_copy(update=optional)
