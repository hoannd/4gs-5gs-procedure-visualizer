"""Name the requests to a callback address (SAD-PSIM-001, C.5.4).

The receiver of a notification selects its path, so no table can have it. A
header can name the notification. If not, an earlier request can have given
the address. That request can be on another connection, and S4 can decode it
in another process. So the second way needs the records of the whole trace.
"""

from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from typing import Final

from psim_core.decoding.raw_pdu import FieldValues
from psim_core.model.message_record import MessageIdentifier, MessageRecord
from psim_core.model.protocol_adapter import (
    NotificationMapping,
    NotificationRule,
    ProtocolAdapter,
)
from psim_core.model.vocabulary import MessageKind

METHOD: Final = "method"
PATH: Final = "path"
AUTHORITY: Final = "authority"
CALLBACK: Final = "callback"
RESPONSE_SUFFIX: Final = ".response"
UNKNOWN_SUFFIX: Final = ".unknown"


def build_operation_names(
    protocol: str, operation: str, *, is_response: bool = False
) -> dict[str, str]:
    """Return the standard name and the words for a person."""
    suffix, word = (
        (RESPONSE_SUFFIX, "Response") if is_response else ("", "Request")
    )
    return {
        "msg_type": f"{protocol}.{operation}{suffix}",
        "msg_name": f"{operation} {word}",
    }


class NotificationRules:
    """The rules `message.notifications` of one adapter."""

    def __init__(self, mapping: NotificationMapping) -> None:
        """Take the rules."""
        self._mapping = mapping
        self._by_callback = {
            value.casefold(): rule
            for rule in mapping.types
            for value in (rule.operation, *rule.callbacks)
        }
        self._by_operation = {rule.operation: rule for rule in mapping.types}
        self._by_giver: dict[str, list[NotificationRule]] = defaultdict(list)
        for rule in mapping.types:
            for operation in rule.after:
                self._by_giver[operation].append(rule)

    def read_header(self, fields: FieldValues) -> str | None:
        """Return the name of the notification that the header has."""
        names = fields.get(self._mapping.name_field, ())
        values = fields.get(self._mapping.value_field, ())
        if self._mapping.header not in names or len(names) != len(values):
            return None
        value = values[names.index(self._mapping.header)]
        # Parameters, such as the version of the API, follow the name.
        return value.partition(";")[0].strip()

    def read_authority(self, fields: FieldValues) -> str | None:
        """Return the first part of the address of a request."""
        return fields.get(self._mapping.authority_field, (None,))[0]

    def find_by_header(self, callback: str | None) -> NotificationRule | None:
        """Return the rule for a value of the header."""
        return self._by_callback.get((callback or "").casefold())

    def get_rule(self, operation: str) -> NotificationRule:
        """Return the rule of an operation in the table."""
        return self._by_operation[operation]

    def list_given_addresses(
        self, operation: str, fields: FieldValues
    ) -> tuple[MessageIdentifier, ...]:
        """Return the addresses that the request of an operation gives."""
        return tuple(
            _build_identifier(
                rule, value.removeprefix(prefix).partition("://")[2]
            )
            for rule in self._by_giver.get(operation, ())
            if rule.id is not None
            for prefix in (f"{rule.uri}:",)
            for value in fields.get(self._mapping.body_field, ())
            if value.startswith(prefix) and "://" in value
        )

    def list_used_addresses(
        self, rule: NotificationRule, authority: str | None, path: str
    ) -> tuple[MessageIdentifier, ...]:
        """Return the address of a notification, as its receiver gave it."""
        if authority is None or rule.id is None:
            return ()
        address = f"{authority}{path.partition('?')[0]}"
        for ending in rule.endings:
            address = address.removesuffix(ending)
        return (_build_identifier(rule, address),)

    def list_targets(
        self, record: MessageRecord
    ) -> Iterator[tuple[str, NotificationRule]]:
        """Return each method and address that the record explains."""
        for item in record.ids:
            rule = self._by_operation.get(item.role or "")
            if rule is None or item.kind != rule.id:
                continue
            for ending in rule.endings or ("",):
                yield f"{rule.method} {item.value}{ending}", rule


def _build_identifier(
    rule: NotificationRule, address: str
) -> MessageIdentifier:
    return MessageIdentifier(
        kind=rule.id or "",
        value=_normalize_address(address),
        role=rule.operation,
    )


def _normalize_address(address: str) -> str:
    """Return the address with the host in small letters."""
    host, slash, path = address.partition("/")
    return f"{host.lower()}{slash}{path}"


@dataclass(frozen=True, slots=True)
class _Waiting:
    """The messages without a name, until the trace ends."""

    requests: list[MessageRecord]
    responses: list[MessageRecord]


class NotificationNamer:
    """Name the notifications that have no header, from the whole trace."""

    def __init__(self, adapters: Iterable[ProtocolAdapter]) -> None:
        """Take the adapters of all protocols."""
        self._rules = {
            adapter.adapter: NotificationRules(adapter.message.notifications)
            for adapter in adapters
            if adapter.message.notifications is not None
        }

    def name(self, records: Iterable[MessageRecord]) -> Iterator[MessageRecord]:
        """Return all records. Those without a name come last.

        An address counts for the whole trace, because the records do not
        have the order of the trace. An address that belongs to two
        notifications names none of them.
        """
        known: dict[tuple[str, str], set[str]] = defaultdict(set)
        waiting = _Waiting([], [])
        for record in records:
            rules = self._rules.get(record.protocol)
            if rules is None:
                yield record
                continue
            for target, rule in rules.list_targets(record):
                known[record.protocol, target].add(rule.operation)
            unknown = f"{record.protocol}{UNKNOWN_SUFFIX}"
            if record.msg_type == unknown and (
                record.kind is MessageKind.REQUEST
            ):
                waiting.requests.append(record)
            elif record.msg_type == f"{unknown}{RESPONSE_SUFFIX}":
                waiting.responses.append(record)
            else:
                yield record
        yield from self._name_waiting(waiting, known)

    def _name_waiting(
        self,
        waiting: _Waiting,
        known: Mapping[tuple[str, str], set[str]],
    ) -> Iterator[MessageRecord]:
        operations: dict[tuple[str, str | None], str] = {}
        for record in waiting.requests:
            method, authority, path = (
                record.attrs.get(name) for name in (METHOD, AUTHORITY, PATH)
            )
            address = _normalize_address(
                f"{authority}{(path or '').partition('?')[0]}"
            )
            found = known.get((record.protocol, f"{method} {address}"), set())
            if authority is None or len(found) != 1:
                yield record
                continue
            (operation,) = found
            operations[record.protocol, record.txn] = operation
            yield self._name_request(record, operation)
        for record in waiting.responses:
            name = operations.get((record.protocol, record.txn))
            yield (
                record
                if name is None or record.txn is None
                else record.model_copy(
                    update=build_operation_names(
                        record.protocol, name, is_response=True
                    )
                )
            )

    def _name_request(
        self, record: MessageRecord, operation: str
    ) -> MessageRecord:
        rules = self._rules[record.protocol]
        address = rules.list_used_addresses(
            rules.get_rule(operation),
            record.attrs[AUTHORITY],
            record.attrs[PATH],
        )
        return record.model_copy(
            update={
                **build_operation_names(record.protocol, operation),
                "msg_code": record.attrs[METHOD],
                "ids": (*record.ids, *address),
                "attrs": {
                    name: value
                    for name, value in record.attrs.items()
                    if name not in {METHOD, AUTHORITY, PATH}
                },
            }
        )
