"""Take the values of one message with the rules of its adapter (C.5.2)."""

import re
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from functools import cache
from ipaddress import ip_address
from typing import Final

from psim_core.decoding.message_ends import (
    MessageEnds,
    PDUCarrier,
    list_node_types,
)
from psim_core.decoding.raw_pdu import FieldValues
from psim_core.model.message_record import CauseClass, MessageIdentifier
from psim_core.model.protocol_adapter import (
    TEMPLATE_NAME,
    TEMPLATE_VALUE,
    CauseSource,
    IdentifierScope,
    IdentifierSource,
    MappedAttribute,
    NodeScope,
    PartnerForm,
    ProtocolAdapter,
)
from psim_core.model.vocabulary import MessageKind

_HEX_NUMBER: Final = re.compile(r"0x[0-9a-fA-F]+")
_BYTES: Final = re.compile(r"[0-9a-f]{2}(:[0-9a-f]{2})+")
_IPV4_BYTES: Final = 4
_IPV6_BYTES: Final = 16
_BOOLEANS: Final = {"True": "1", "False": "0"}


def normalize_value(value: str) -> str:
    """Return a number in decimal, and a boolean as 1 or 0.

    The dissector writes one kind of field as `0x41` and another one as `65`.
    An adapter always has the decimal form.
    """
    if _HEX_NUMBER.fullmatch(value):
        return str(int(value, 16))
    return _BOOLEANS.get(value, value)


def get_first_value(values: FieldValues, field: str) -> str | None:
    """Return the first value in the form of the adapters."""
    found = values.get(field)
    return normalize_value(found[0]) if found else None


@dataclass(frozen=True, slots=True)
class MessageValues:
    """The fields of one message and the place where it was seen."""

    adapter: ProtocolAdapter
    fields: FieldValues
    carrier: PDUCarrier
    ends: MessageEnds
    kind: MessageKind

    def list_identifiers(
        self, parameters: Mapping[str, str]
    ) -> tuple[MessageIdentifier, ...]:
        """Return each identifier once.

        Args:
            parameters: Values from the path of a request, by their kind.
        """
        found = [
            identifier
            for kind in self.adapter.ids
            for source in self.adapter.list_sources(kind)
            for identifier in self._read_identifiers(kind, source)
        ]
        found += [
            MessageIdentifier(
                kind=kind,
                value=value,
                scope=next(
                    (
                        self._find_scope(source.scope)
                        for source in self.adapter.list_sources(kind)
                    ),
                    None,
                ),
            )
            for kind, value in parameters.items()
        ]
        return tuple(dict.fromkeys(found))

    def _read_identifiers(
        self, kind: str, source: IdentifierSource
    ) -> Iterator[MessageIdentifier]:
        values = self.fields.get(source.field, ())
        for index, value in enumerate(values):
            if source.occurrence not in {None, index + 1}:
                continue
            text = _cut_value(value, source.pattern)
            if text is None or text in (source.omit or ()):
                continue
            text = self._fill_template(source, text)
            if text is None:
                continue
            address = self._find_partner(source.with_, index, len(values))
            if source.with_form is PartnerForm.ADDRESS_BYTES:
                address = _read_address(address)
            role = self._find_partner(source.role_from, index, len(values))
            if role is not None:
                role = normalize_value(role)
                role = (source.roles or {}).get(role, role)
            yield MessageIdentifier(
                kind=kind,
                value=f"{source.prefix or ''}{text}",
                role=role or source.role,
                scope=address or self._find_scope(source.scope),
            )

    def _fill_template(
        self, source: IdentifierSource, value: str
    ) -> str | None:
        """Return the value with the other fields, None if one is missing."""
        if source.template is None:
            return value
        names = {TEMPLATE_VALUE: value}
        for field in source.template_fields:
            found = self.fields.get(field)
            if not found:
                return None
            names[field] = found[0]
        return TEMPLATE_NAME.sub(lambda match: names[match[1]], source.template)

    def _find_partner(
        self, field: str | None, index: int, count: int
    ) -> str | None:
        """Return the value of another field that belongs to a value."""
        partners = self.fields.get(field, ()) if field else ()
        if len(partners) == count:
            return partners[index]
        # One address for all, or no way to know which one belongs to it.
        return partners[0] if len(partners) == 1 else None

    def _find_scope(
        self, scope: IdentifierScope | NodeScope | None
    ) -> str | None:
        if isinstance(scope, NodeScope):
            return next(
                (
                    node.name
                    for node in (self.ends.source, self.ends.destination)
                    if node is not None and scope.node in list_node_types(node)
                ),
                None,
            )
        match scope:
            case None:
                return None
            case IdentifierScope.SENDER:
                return self.carrier.src_ip
            case IdentifierScope.RECEIVER:
                return self.carrier.dst_ip
            case IdentifierScope.SERVER:
                server = (
                    self.ends.destination
                    if self.kind is MessageKind.REQUEST
                    else self.ends.source
                )
                return server.name if server else None

    def read_attributes(self) -> dict[str, str]:
        """Return the attributes that the message has."""
        attributes = {}
        for name, source in self.adapter.attrs.items():
            attribute = (
                MappedAttribute(field=source)
                if isinstance(source, str)
                else source
            )
            for value in self.fields.get(attribute.field, ()):
                text = _cut_value(value, attribute.pattern)
                if text is not None:
                    text = _BOOLEANS.get(text, text)
                    attributes[name] = (attribute.map or {}).get(
                        normalize_value(text), text
                    )
                    break
        return attributes

    def read_transaction(self) -> str | None:
        """Return the key that a request and its response share."""
        if self.kind is MessageKind.INDICATION:
            return None
        return join_first_values(self.fields, self.adapter.txn or ())

    def read_cause(self) -> tuple[str | None, CauseClass | None]:
        """Return the cause, and what it means in an answer."""
        source = self.adapter.cause
        if source is None:
            return None, None
        for field in source.fields:
            value = get_first_value(self.fields, field)
            if value is not None:
                return (
                    _name_cause(source, field, value),
                    self._classify_cause(source, value),
                )
        return None, None

    def _classify_cause(
        self, source: CauseSource, value: str
    ) -> CauseClass | None:
        # In a request, the cause is a reason and not a result.
        if self.kind not in {MessageKind.RESPONSE, MessageKind.REJECT}:
            return None
        return (
            CauseClass.ACCEPT if value in source.accept else CauseClass.REJECT
        )


def _read_address(value: str | None) -> str | None:
    """Return the first IP address in the bytes of a transport address.

    A node with both versions gives 4 bytes of IPv4, and then 16 of IPv6.
    """
    if value is None:
        return None
    data = bytes.fromhex(value.replace(":", ""))
    if len(data) in {_IPV4_BYTES, _IPV4_BYTES + _IPV6_BYTES}:
        return str(ip_address(data[:_IPV4_BYTES]))
    return str(ip_address(data)) if len(data) == _IPV6_BYTES else None


def join_first_values(values: FieldValues, fields: Sequence[str]) -> str | None:
    """Return the first value of each field, or None if one is missing."""
    found = [values[field][0] for field in fields if field in values]
    return ",".join(found) if found and len(found) == len(fields) else None


def _cut_value(value: str, pattern: str | None) -> str | None:
    # S4 calls this for each value of a JSON body and each pattern, so the
    # third character is looked at first.
    if value[2:3] == ":" and _BYTES.fullmatch(value):
        # The dissector writes bytes with colons in one output only.
        value = value.replace(":", "")
    if pattern is None:
        return value
    match = _compile_pattern(pattern).search(value)
    return match[1] if match else None


@cache
def _compile_pattern(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern)


def _name_cause(source: CauseSource, field: str, value: str) -> str:
    names = (source.names or {}).get(field)
    if names is None:
        return value
    return f"{field.rpartition('.')[2]}:{names.get(value, value)}"
