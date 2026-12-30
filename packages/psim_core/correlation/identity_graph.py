"""Identity graph: which messages one UE sent or received (SAD C.6.3)."""

from collections.abc import Collection
from dataclasses import dataclass, field
from typing import Final, NamedTuple

from psim_core.correlation.link_rule_set import (
    Ending,
    Handle,
    Side,
    ValueKey,
)
from psim_core.model import MessageKey

_SIDES: Final = (Side.LEFT, Side.RIGHT)


class LinkEvent(NamedTuple):
    """A rule that found two UE Contexts for one UE, and its evidence.

    A context has the name of its first unit.
    """

    first: MessageKey
    second: MessageKey
    rule: str
    evidence_key: MessageKey


@dataclass(slots=True)
class _Context:
    has_handle: bool = False
    # The value of each kind of permanent identifier.
    subscribers: dict[str, str] = field(default_factory=dict)
    # Each value of a kind that a rule replaces, with the place of the unit
    # that named it last.
    replaced: dict[str, dict[ValueKey, int]] = field(default_factory=dict)


@dataclass(slots=True)
class _Holders:
    """Units that hold one identifier, by the side of the rule.

    One unit is enough for a side that is linked. Until the other side
    arrives, each unit waits here.
    """

    units: dict[Side, list[MessageKey]] = field(
        default_factory=lambda: {side: [] for side in _SIDES}
    )


@dataclass(slots=True)
class _Lifetime:
    """The time in which one value belongs to one UE."""

    number: int
    last_unit: MessageKey
    # By the space of the rule.
    holders: dict[str, _Holders] = field(default_factory=dict)
    # The protocols with a message that gave the value to the UE.
    givers: set[str] = field(default_factory=set)
    roles: set[str] = field(default_factory=set)
    ends_at: int | None = None


class IdentityGraph:
    """Union-find over the units, which never joins two subscribers.

    Add the units in the order of the trace: the root of a context is always
    its first unit.
    """

    def __init__(self, replaced_kinds: Collection[str] = ()) -> None:
        """Start with no unit.

        Args:
            replaced_kinds: Identifiers of which a rule keeps the newest.
        """
        self._replaced_kinds = replaced_kinds
        self._now = 0
        self._parents: dict[MessageKey, MessageKey] = {}
        self._places: dict[MessageKey, int] = {}
        self._contexts: dict[MessageKey, _Context] = {}
        self._lifetimes: dict[ValueKey, _Lifetime] = {}
        self.merges: list[LinkEvent] = []
        self.conflicts: list[LinkEvent] = []

    def move_to(self, ts: int) -> None:
        """Set the time of the message that comes next."""
        self._now = ts

    def add_unit(self, unit: MessageKey) -> None:
        """Open a context for a unit. A later link can join it to others."""
        self._parents[unit] = unit
        self._places[unit] = len(self._places)
        self._contexts[unit] = _Context()

    def find(self, unit: MessageKey) -> MessageKey:
        """Return the first unit of the context."""
        root = unit
        while self._parents[root] != root:
            root = self._parents[root]
        while self._parents[unit] != root:
            self._parents[unit], unit = root, self._parents[unit]
        return root

    def has_handle(self, unit: MessageKey) -> bool:
        """Tell whether the context has an identifier that a rule reads."""
        return self._contexts[self.find(unit)].has_handle

    def has_subscriber(self, unit: MessageKey) -> bool:
        """Tell whether the context has a permanent identifier."""
        return bool(self._contexts[self.find(unit)].subscribers)

    def link(
        self,
        unit: MessageKey,
        other: MessageKey,
        rule: str,
        evidence_key: MessageKey,
    ) -> bool:
        """Join the contexts of two units.

        Args:
            unit: The unit that has the evidence.
            other: A unit of the other context.
            rule: The name of the rule.
            evidence_key: The message with the evidence.

        Returns:
            False when the contexts belong to two subscribers. They stay
            apart, and the graph keeps the conflict.
        """
        roots = {self.find(unit), self.find(other)}
        if len(roots) == 1:
            return True
        first, second = sorted(roots, key=self._places.__getitem__)
        event = LinkEvent(first, second, rule, evidence_key)
        kept, joined = self._contexts[first], self._contexts[second]
        if any(
            kept.subscribers.get(space, value) != value
            for space, value in joined.subscribers.items()
        ):
            self.conflicts.append(event)
            return False
        # A new unit that enters a context is not a merge of two contexts.
        if kept.has_handle and joined.has_handle and second != unit:
            self.merges.append(event)
        self._parents[second] = first
        kept.has_handle |= joined.has_handle
        kept.subscribers |= joined.subscribers
        for kind, places in joined.replaced.items():
            known = kept.replaced.setdefault(kind, {})
            for key, place in places.items():
                known[key] = max(place, known.get(key, place))
        del self._contexts[second]
        return True

    def add_handle(
        self, unit: MessageKey, handle: Handle, evidence_key: MessageKey
    ) -> bool:
        """Give an identifier to the context of a unit.

        Returns:
            True when an earlier unit had the identifier, and the two
            contexts are now one.
        """
        if handle.is_permanent:
            context = self._contexts[self.find(unit)]
            known = context.subscribers.setdefault(handle.space, handle.value)
            if known != handle.value:
                # One message names two subscribers. The first one has it.
                self._add_second_subscriber(unit, handle, evidence_key)
                return False
        lifetime = self._enter_lifetime(unit, handle)
        holders = lifetime.holders.setdefault(handle.space, _Holders()).units
        others = [
            other
            for side in _SIDES
            if handle.side & _get_opposite(side)
            for other in holders[side]
        ]
        # Each of them must answer, so no generator here.
        links = [
            self.link(unit, other, handle.rule, evidence_key)
            for other in dict.fromkeys(others)
            if other != unit
        ]
        lifetime.last_unit = unit
        context = self._contexts[self.find(unit)]
        context.has_handle = True
        if handle.identifier.kind in self._replaced_kinds:
            context.replaced.setdefault(handle.identifier.kind, {})[
                handle.value_key
            ] = self._places[unit]
        for side in _SIDES:
            if not handle.side & side:
                continue
            if holders[_get_opposite(side)] or handle.side is Side.BOTH:
                # The newest unit has the identifier now. In a conflict, the
                # network gave the number again, to another UE.
                holders[side] = [unit]
            else:
                holders[side].append(unit)
        return any(links)

    def get_lifetime_number(self, handle: Handle) -> int:
        """Return how many lifetimes the value had before this one."""
        lifetime = self._lifetimes.get(handle.value_key)
        return 0 if lifetime is None else lifetime.number

    def end_values(self, handles: Collection[Handle], ending: Ending) -> None:
        """End those of the values that the rule is about."""
        for handle in handles:
            lifetime = self._lifetimes.get(handle.value_key)
            if (
                lifetime is not None
                and handle.identifier.kind in ending.kinds
                # With no known role, the rule can be about another number.
                and (
                    ending.roles is None
                    or not lifetime.roles.isdisjoint(ending.roles)
                )
            ):
                self._end(lifetime, ending)

    def keep_newest_value(self, unit: MessageKey, ending: Ending) -> None:
        """End all values of the UE except the one that it named last."""
        root = self.find(unit)
        for kind in ending.kinds:
            places = self._contexts[root].replaced.get(kind)
            if not places:
                continue
            newest = max(places, key=places.__getitem__)
            for key in places.keys() - {newest}:
                lifetime = self._lifetimes[key]
                # Another UE can have the value by now.
                if self.find(lifetime.last_unit) == root:
                    self._end(lifetime, ending)
            self._contexts[root].replaced[kind] = {newest: places[newest]}

    def _end(self, lifetime: _Lifetime, ending: Ending) -> None:
        if lifetime.ends_at is None:
            lifetime.ends_at = self._now + ending.after

    def _enter_lifetime(self, unit: MessageKey, handle: Handle) -> _Lifetime:
        """Return the lifetime of the value, a new one after its end."""
        lifetime = self._lifetimes.get(handle.value_key)
        protocol = handle.protocol
        if (
            lifetime is None
            or (lifetime.ends_at is not None and self._now > lifetime.ends_at)
            or (
                handle.is_assigned
                and self.find(lifetime.last_unit) != self.find(unit)
                # Two protocols can give one value, one after the other. A
                # protocol that gives it again gives it to another UE.
                and (not lifetime.givers or protocol in lifetime.givers)
            )
        ):
            number = 0 if lifetime is None else lifetime.number + 1
            lifetime = _Lifetime(number, unit)
            self._lifetimes[handle.value_key] = lifetime
        if handle.is_assigned:
            lifetime.givers.add(protocol)
        if handle.identifier.role is not None:
            lifetime.roles.add(handle.identifier.role)
        return lifetime

    def _add_second_subscriber(
        self, unit: MessageKey, handle: Handle, evidence_key: MessageKey
    ) -> None:
        lifetime = self._lifetimes.get(handle.value_key)
        holders = lifetime.holders.get(handle.space) if lifetime else None
        known = holders.units[Side.LEFT] if holders else []
        for other in known or [unit]:
            first, second = sorted(
                (self.find(unit), self.find(other)),
                key=self._places.__getitem__,
            )
            self.conflicts.append(
                LinkEvent(first, second, handle.rule, evidence_key)
            )


def _get_opposite(side: Side) -> Side:
    return Side.RIGHT if side is Side.LEFT else Side.LEFT
