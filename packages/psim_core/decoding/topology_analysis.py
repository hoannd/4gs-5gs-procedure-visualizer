"""Suggest the type of each node from its role in the protocols (C.2.3)."""

import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator, Mapping
from ipaddress import ip_address

from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.model.node_type_rules import (
    ChainRule,
    ConnectionRule,
    DirectionRule,
    NodeHint,
    NodeTypeRules,
    SessionRule,
)
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.topology_draft import (
    NodeSuggestion,
    ObservedHint,
    SuggestionState,
    TopologyDraft,
    TopologyDraftInputs,
)
from psim_core.model.topology_map import NodeType
from psim_core.model.trace_reports import Transport

type _Pair = tuple[str, str]
type _ConnectionKey = tuple[Transport, int | frozenset[Endpoint]]


class TopologyAnalysis:
    """Collect what the frames of a trace show about its nodes."""

    def __init__(self, rules: NodeTypeRules, probe: ProbeRules) -> None:
        """Take the rules of the types, and the names of the protocols."""
        self._rules = rules
        self._signalling = tuple(p.count_field for p in probe.signalling)
        self._tls_field = probe.tls.record_field
        self._connections: dict[_ConnectionKey, _Connection] = {}
        self._messages = [_Messages(rule) for rule in rules.messages]
        self._chains = [_Chain(rule) for rule in rules.chains]
        self._sessions = [_Session(rule) for rule in rules.sessions]
        self._observers: tuple[_Messages | _Chain | _Session, ...] = (
            *self._messages,
            *self._chains,
            *self._sessions,
        )
        self._network_fields = {
            name
            for rule in rules.sessions
            for name in (rule.lone.present, rule.lone.absent)
        }
        self._seen_fields: set[str] = set()

    def watch(self, frames: Iterable[ProbeFrame]) -> Iterator[ProbeFrame]:
        """Yield the same frames, and read each one on its way."""
        for frame in frames:
            self._add(frame)
            yield frame

    def _add(self, frame: ProbeFrame) -> None:
        self._add_to_connection(frame)
        self._seen_fields |= self._network_fields & frame.fields.keys()
        pair = (frame.source.address, frame.destination.address)
        for observer in self._observers:
            count = observer.patterns.count_matches(frame.fields)
            if count:
                observer.add(pair, count)

    def _add_to_connection(self, frame: ProbeFrame) -> None:
        key = (
            frame.transport,
            frozenset((frame.source, frame.destination))
            if frame.stream is None
            else frame.stream,
        )
        connection = self._connections.get(key)
        if connection is None:
            connection = self._connections[key] = _Connection(frame)
        if frame.is_opening and connection.opened_by is None:
            connection.opened_by = (
                frame.source.address,
                frame.destination.address,
            )
        connection.has_payload |= frame.has_payload
        connection.is_decoded |= frame.is_decoded
        connection.is_signalling |= any(
            name in frame.fields
            for name in (*self._signalling, self._tls_field)
        )
        for number, rule in enumerate(self._rules.connections):
            if rule.field in frame.fields:
                connection.rules.add(number)

    def build_draft(self, inputs: TopologyDraftInputs) -> TopologyDraft:
        """Return the draft. Call it after the last frame."""
        hints: defaultdict[str, _Hints] = defaultdict(_Hints)
        for connection in self._connections.values():
            # Payload without a protocol can be signalling on a new port.
            if connection.is_signalling or (
                connection.has_payload and not connection.is_decoded
            ):
                for address in connection.addresses:
                    hints[address].touch()
        self._apply_connections(hints)
        for messages in self._messages:
            messages.apply(hints)
        for chain in self._chains:
            chain.apply(hints)
        # The type of the sender must not depend on the order of the rules.
        firm = {address: item.firm_types for address, item in hints.items()}
        for session in self._sessions:
            session.apply(hints, firm, self._seen_fields)
        nodes = [
            item.build_suggestion(address) for address, item in hints.items()
        ]
        return TopologyDraft(
            schema_version=1,
            inputs=inputs,
            nodes=tuple(sorted(nodes, key=_get_place)),
            known_types=self._rules.list_types(),
        )

    def _apply_connections(self, hints: Mapping[str, _Hints]) -> None:
        for connection in self._connections.values():
            for number in sorted(connection.rules):
                _apply_connection(
                    self._rules.connections[number], connection, hints
                )


class _Connection:
    """What the frames between two endpoints show."""

    def __init__(self, first: ProbeFrame) -> None:
        self.addresses = (first.source.address, first.destination.address)
        # The client and the server. The port numbers do not tell them.
        self.opened_by: _Pair | None = None
        self.has_payload = False
        self.is_decoded = False
        self.is_signalling = False
        self.rules: set[int] = set()


def _apply_connection(
    rule: ConnectionRule, connection: _Connection, hints: Mapping[str, _Hints]
) -> None:
    client, server = connection.opened_by or connection.addresses
    is_open = connection.opened_by is not None
    hints[client].add((rule.client if is_open else None) or rule.either)
    hints[server].add((rule.server if is_open else None) or rule.either)


class _Patterns:
    """The condition of a rule."""

    def __init__(self, patterns: Mapping[str, str]) -> None:
        self._names = tuple(patterns)
        self._patterns = tuple(re.compile(text) for text in patterns.values())

    def count_matches(self, fields: Mapping[str, tuple[str, ...]]) -> int:
        """Return how many messages of the frame fit."""
        if self._names[0] not in fields:
            # Most rules leave here, for each frame of a long trace.
            return 0
        columns = [fields.get(name, ()) for name in self._names]
        if len({len(column) for column in columns}) != 1:
            # Nobody can see which values belong to one message.
            return 0
        return sum(
            all(
                pattern.fullmatch(value)
                for pattern, value in zip(self._patterns, values, strict=True)
            )
            for values in zip(*columns, strict=True)
        )


class _Messages:
    """The ends of the messages of one rule."""

    def __init__(self, rule: DirectionRule) -> None:
        self.patterns = _Patterns(rule.when)
        self._rule = rule
        self._senders: Counter[str] = Counter()
        self._receivers: Counter[str] = Counter()

    def add(self, pair: _Pair, count: int) -> None:
        sender, receiver = pair
        self._senders[sender] += count
        self._receivers[receiver] += count

    def apply(self, hints: Mapping[str, _Hints]) -> None:
        relays = self._senders.keys() & self._receivers.keys()
        for hint, ends in (
            (self._rule.sender, self._senders),
            (self._rule.receiver, self._receivers),
        ):
            if hint is not None:
                for address, count in ends.items():
                    hints[address].add(
                        hint, count, is_relayed=address in relays
                    )


class _Chain:
    """The ways of a request from node to node."""

    def __init__(self, rule: ChainRule) -> None:
        self.patterns = _Patterns(rule.when)
        self._rule = rule
        self._receivers: set[str] = set()
        self._first_hops: Counter[_Pair] = Counter()
        self._next_hops: Counter[_Pair] = Counter()

    def add(self, pair: _Pair, count: int) -> None:
        sender, receiver = pair
        hops = (
            self._next_hops if sender in self._receivers else self._first_hops
        )
        hops[pair] += count
        self._receivers.add(receiver)

    def apply(self, hints: Mapping[str, _Hints]) -> None:
        middles = {sender for sender, _ in self._next_hops}
        for (sender, receiver), count in self._first_hops.items():
            if receiver in middles:
                hints[sender].add(self._rule.first, count)
        for (sender, receiver), count in self._next_hops.items():
            hints[sender].add(self._rule.middle, count)
            hints[receiver].add(self._rule.last, count)


class _Session:
    """The sessions from a control plane to a user plane."""

    def __init__(self, rule: SessionRule) -> None:
        self.patterns = _Patterns(rule.when)
        self._rule = rule
        self._pairs: Counter[_Pair] = Counter()

    def add(self, pair: _Pair, count: int) -> None:
        self._pairs[pair] += count

    def apply(
        self,
        hints: Mapping[str, _Hints],
        firm: Mapping[str, frozenset[NodeType]],
        seen_fields: set[str],
    ) -> None:
        lone = self._rule.lone
        is_lone = lone.present in seen_fields and lone.absent not in seen_fields
        for (sender, receiver), count in self._pairs.items():
            types = firm.get(sender, frozenset())
            hint = (
                self._rule.receiver_by_sender.get(next(iter(types)))
                if len(types) == 1
                else None
            )
            if hint is not None:
                hints[receiver].add(hint, count)
                continue
            pair = lone if is_lone and not types else self._rule.unknown
            hints[sender].add(pair.sender, count)
            hints[receiver].add(pair.receiver, count)


class _Hints:
    """All hints about one address."""

    def __init__(self) -> None:
        # In the order of the rules, with the number of observations.
        self._items: list[tuple[NodeHint, bool]] = []
        self._counts: list[int] = []

    def touch(self) -> None:
        """Put the address into the draft, although no rule fits."""

    def add(
        self, hint: NodeHint, count: int = 1, *, is_relayed: bool = False
    ) -> None:
        item = (hint, is_relayed)
        if item in self._items:
            self._counts[self._items.index(item)] += count
        else:
            self._items.append(item)
            self._counts.append(count)

    @property
    def firm_types(self) -> frozenset[NodeType]:
        """Return the types of the hints that decide."""
        return frozenset(
            hint.types[0]
            for hint, is_relayed in self._items
            if not is_relayed and len(hint.types) == 1
        )

    def build_suggestion(self, address: str) -> NodeSuggestion:
        state = self._find_state()
        suggestion = NodeSuggestion(
            address=address,
            state=state,
            hints=tuple(
                ObservedHint(
                    types=hint.types,
                    reason=hint.reason,
                    observations=count,
                    is_relayed=is_relayed,
                )
                for (hint, is_relayed), count in zip(
                    self._items, self._counts, strict=True
                )
            ),
        )
        if state is not SuggestionState.SUGGESTED:
            return suggestion
        (node_type,) = self.firm_types
        return suggestion.model_copy(update={"type": node_type})

    def _find_state(self) -> SuggestionState:
        firm = self.firm_types
        if firm:
            # A hint with a choice cannot decide, but it can contradict.
            is_clear = len(firm) == 1 and all(
                firm <= set(hint.types)
                for hint, is_relayed in self._items
                if not is_relayed
            )
            return (
                SuggestionState.SUGGESTED
                if is_clear
                else SuggestionState.SEVERAL_TYPES
            )
        if any(is_relayed for _, is_relayed in self._items):
            return SuggestionState.RELAY
        if self._items:
            return SuggestionState.UNCERTAIN
        return SuggestionState.NO_HINT


def _get_place(node: NodeSuggestion) -> tuple[bool, int, int]:
    address = ip_address(node.address)
    is_suggested = node.state is SuggestionState.SUGGESTED
    return is_suggested, address.version, int(address)
