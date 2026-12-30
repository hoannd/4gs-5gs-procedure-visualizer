"""Identity graph: which messages one UE sent or received (SAD C.6.3)."""

from dataclasses import dataclass, field
from typing import Final, NamedTuple

from psim_core.correlation.link_rule_set import Handle, Side
from psim_core.model import MessageKey

type _HandleKey = tuple[str, str, str | None]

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


@dataclass(slots=True)
class _Holders:
    """Units that hold one identifier, by the side of the rule.

    One unit is enough for a side that is linked. Until the other side
    arrives, each unit waits here.
    """

    units: dict[Side, list[MessageKey]] = field(
        default_factory=lambda: {side: [] for side in _SIDES}
    )


class IdentityGraph:
    """Union-find over the units, which never joins two subscribers.

    Add the units in the order of the trace: the root of a context is always
    its first unit.
    """

    def __init__(self) -> None:
        """Start with no unit."""
        self._parents: dict[MessageKey, MessageKey] = {}
        self._places: dict[MessageKey, int] = {}
        self._contexts: dict[MessageKey, _Context] = {}
        self._holders: dict[_HandleKey, _Holders] = {}
        self.merges: list[LinkEvent] = []
        self.conflicts: list[LinkEvent] = []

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
        holders = self._holders.setdefault(handle.key, _Holders()).units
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
        self._contexts[self.find(unit)].has_handle = True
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

    def _add_second_subscriber(
        self, unit: MessageKey, handle: Handle, evidence_key: MessageKey
    ) -> None:
        holders = self._holders.get(handle.key)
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
