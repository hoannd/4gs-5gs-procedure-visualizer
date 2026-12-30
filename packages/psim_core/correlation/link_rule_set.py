"""Link rules that S5 reads, with their revision (SAD C.6.2)."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from enum import Flag, auto
from functools import cached_property
from typing import Final, NamedTuple

from psim_core.model import LinkRules, MessageRecord
from psim_core.model.durations import parse_duration
from psim_core.model.errors import InputDataError
from psim_core.model.link_rules import (
    LinkMatch,
    LinkRule,
    LinkRuleKind,
    LinkSide,
    LinkStrength,
)
from psim_core.model.message_record import MessageIdentifier

_LINK_KINDS: Final = (LinkRuleKind.ADDRESSED, LinkRuleKind.SHARED_VALUE)
# Rules about the life of a value. They join nothing.
_LIFETIME_KINDS: Final = (
    LinkRuleKind.EXPIRE,
    LinkRuleKind.REPLACE,
    LinkRuleKind.ASSIGN,
)

# An identifier with no regard to the protocol that names it.
type ValueKey = tuple[str, str, str | None]


class Side(Flag):
    """Sides of a rule on which a message stands."""

    LEFT = auto()
    RIGHT = auto()
    BOTH = LEFT | RIGHT


class Handle(NamedTuple):
    """An identifier in the form in which one rule compares it.

    Two messages with the same `space`, `value` and `scope` belong to one UE,
    as soon as the trace has both sides of the rule.
    """

    rule: str
    kind: LinkRuleKind
    # The rule, or the first of the rules that name the same subscriber.
    space: str
    value: str
    scope: str | None
    side: Side
    is_permanent: bool
    # The first of all rules that read the same identifier. Such rules name
    # one thing, so its value ends for all of them at once.
    family: str
    protocol: str
    identifier: MessageIdentifier
    # The message gives this value to its UE, maybe after another UE had it.
    is_assigned: bool

    @property
    def key(self) -> tuple[str, str, str | None]:
        """What must be equal."""
        return self.space, self.value, self.scope

    @property
    def value_key(self) -> ValueKey:
        """What has one lifetime."""
        return self.family, self.value, self.scope


class Ending(NamedTuple):
    """What a message says about the end of some identifiers."""

    kinds: tuple[str, ...]
    roles: tuple[str, ...] | None
    # Nanoseconds between the message and the end.
    after: int
    # True: the UE keeps only its newest value of the kinds. False: the
    # values end that the message and its request name.
    keeps_newest: bool


@dataclass(frozen=True)
class LinkRuleSet:
    """All files of `content/adapters/correlation/`."""

    link_rules_rev: str
    files: tuple[LinkRules, ...]

    def check(self) -> None:
        """Refuse a rule that this version cannot obey.

        Raises:
            InputDataError: There is no rule, two rules have one name, a
                rule is of a kind that arrives later, or a rule about the
                life of a value names an identifier that no rule links.
        """
        if not self._link_rules:
            raise InputDataError("the content has no link rule")
        names = set()
        for rule in self._rules:
            if rule.rule in names:
                raise InputDataError(f"two link rules are named {rule.rule}")
            names.add(rule.rule)
            if rule.kind in _LIFETIME_KINDS:
                self._check_identifiers(rule)
            elif rule.kind is LinkRuleKind.ADJACENT:
                if not rule.triggers:
                    # Else a test of a connection could belong to a UE.
                    raise InputDataError(
                        f"link rule {rule.rule}: a link by time must name "
                        "its messages in `on`"
                    )
            elif (
                rule.kind not in _LINK_KINDS
                or rule.strength is not LinkStrength.STRONG
            ):
                raise InputDataError(
                    f"link rule {rule.rule}: only strong rules of the kinds "
                    f"{' and '.join(_LINK_KINDS)}, and rules of the kind "
                    f"{LinkRuleKind.ADJACENT}, are available"
                )

    def list_handles(self, record: MessageRecord) -> list[Handle]:
        """Return the identifiers that a rule can compare.

        The permanent ones come first, then the others in the order of the
        rules.
        """
        found: dict[tuple[object, ...], Handle] = {}
        for rule in self._link_rules:
            for identifier in record.ids:
                handle = self._build_handle(rule, record, identifier)
                if handle is not None:
                    # The rules for one subscriber give one handle.
                    found.setdefault((handle.key, handle.side), handle)
        return sorted(found.values(), key=lambda item: not item.is_permanent)

    def list_endings(self, record: MessageRecord) -> tuple[Ending, ...]:
        """Return what ends with this message."""
        return self._endings.get(record.msg_type, ())

    def get_reach(self, record: MessageRecord) -> int | None:
        """Return how long after its cause this message can come.

        Returns:
            Nanoseconds, or None when no rule links the message by time.
        """
        return max(
            (
                parse_duration(rule.within)
                for rule in self._adjacent_rules
                if rule.within
                and record.protocol in (rule.adapters or ())
                and record.msg_type in rule.triggers
            ),
            default=None,
        )

    @cached_property
    def replaced_kinds(self) -> frozenset[str]:
        """The identifiers of which a UE can have only the newest value."""
        return frozenset(
            kind
            for endings in self._endings.values()
            for ending in endings
            if ending.keeps_newest
            for kind in ending.kinds
        )

    def _check_identifiers(self, rule: LinkRule) -> None:
        linked = {
            kind for item in self._link_rules for kind in _list_kinds(item)
        }
        for kind in rule.expire or (rule.id,):
            if kind not in linked:
                raise InputDataError(
                    f"link rule {rule.rule}: no rule links the identifier "
                    f"{kind}"
                )

    def _build_handle(
        self,
        rule: LinkRule,
        record: MessageRecord,
        identifier: MessageIdentifier,
    ) -> Handle | None:
        side = _find_side(rule, record, identifier)
        if not side:
            return None
        # A rule of kind `addressed` always compares the address too.
        has_place = rule.match != (LinkMatch.VALUE,)
        if has_place and identifier.scope is None:
            # The same number at an unknown node proves nothing.
            return None
        return Handle(
            rule=rule.rule,
            kind=rule.kind,
            space=self._subscriber_spaces.get(rule.rule, rule.rule),
            value=identifier.value,
            scope=identifier.scope if has_place else None,
            side=Side.BOTH if rule.permanent else side,
            is_permanent=bool(rule.permanent),
            family=self._families[rule.rule],
            protocol=record.protocol,
            identifier=identifier,
            is_assigned=any(
                item.id == identifier.kind
                and (item.roles is None or identifier.role in item.roles)
                for item in self._assignments.get(record.msg_type, ())
            ),
        )

    @cached_property
    def _rules(self) -> tuple[LinkRule, ...]:
        return tuple(rule for file in self.files for rule in file.root)

    @cached_property
    def _link_rules(self) -> tuple[LinkRule, ...]:
        return tuple(rule for rule in self._rules if rule.kind in _LINK_KINDS)

    @cached_property
    def _adjacent_rules(self) -> tuple[LinkRule, ...]:
        return tuple(
            rule for rule in self._rules if rule.kind is LinkRuleKind.ADJACENT
        )

    @cached_property
    def _assignments(self) -> dict[str, tuple[LinkRule, ...]]:
        found: dict[str, tuple[LinkRule, ...]] = {}
        for rule in self._rules:
            if rule.kind is LinkRuleKind.ASSIGN:
                for msg_type in rule.triggers:
                    found[msg_type] = (*found.get(msg_type, ()), rule)
        return found

    @cached_property
    def _endings(self) -> dict[str, tuple[Ending, ...]]:
        found: dict[str, tuple[Ending, ...]] = {}
        for rule in self._rules:
            if rule.kind is LinkRuleKind.EXPIRE:
                kinds = rule.expire or ()
            elif rule.kind is LinkRuleKind.REPLACE and rule.id:
                kinds = (rule.id,)
            else:
                continue
            ending = Ending(
                kinds=kinds,
                roles=rule.roles,
                after=parse_duration(rule.after) if rule.after else 0,
                keeps_newest=rule.kind is LinkRuleKind.REPLACE,
            )
            for msg_type in rule.triggers:
                found[msg_type] = (*found.get(msg_type, ()), ending)
        return found

    @cached_property
    def _subscriber_spaces(self) -> dict[str, str]:
        """Join the permanent rules that have a side in common.

        IMSI in NAS, GTPv2-C and Diameter is one kind of value, although each
        rule names only two of the three.
        """
        return _group_rules([rule for rule in self._rules if rule.permanent])

    @cached_property
    def _families(self) -> dict[str, str]:
        """Join all rules that have a side in common.

        Rules that compare other parts of the identifier stay apart, because
        their values never have the same key. The permanent rules stay apart
        too: the name of a subscriber never ends, although a number that can
        have this name as its value does.
        """
        groups: dict[str, str] = {}
        parts: dict[tuple[bool, bool], list[LinkRule]] = {}
        for rule in self._link_rules:
            has_place = rule.match != (LinkMatch.VALUE,)
            parts.setdefault((has_place, bool(rule.permanent)), []).append(rule)
        for rules in parts.values():
            groups |= _group_rules(rules)
        return groups


def _group_rules(rules: Sequence[LinkRule]) -> dict[str, str]:
    """Return the first rule of the group, for the name of each rule."""
    groups: list[tuple[list[str], list[LinkSide]]] = []
    for rule in rules:
        names, sides = [rule.rule], list(_list_sides(rule))
        others = []
        for group in groups:
            if _has_common_identifier(group[1], sides):
                names, sides = group[0] + names, group[1] + sides
            else:
                others.append(group)
        groups = [*others, (names, sides)]
    return {name: names[0] for names, _ in groups for name in names}


def _find_side(
    rule: LinkRule, record: MessageRecord, identifier: MessageIdentifier
) -> Side:
    if rule.kind is LinkRuleKind.ADDRESSED:
        is_named = (
            record.protocol in (rule.adapters or ())
            and identifier.kind in (rule.ids or ())
            and (
                rule.roles is None
                or identifier.role is None
                or identifier.role in rule.roles
            )
        )
        return Side.BOTH if is_named else Side(0)
    side = Side(0)
    if rule.left and _is_side(rule.left, record, identifier):
        side |= Side.LEFT
    if rule.right and _is_side(rule.right, record, identifier):
        side |= Side.RIGHT
    return side


def _is_side(
    side: LinkSide, record: MessageRecord, identifier: MessageIdentifier
) -> bool:
    return (
        side.adapter == record.protocol
        and side.id == identifier.kind
        and side.role in {None, identifier.role}
        and (side.in_ is None or record.msg_type in side.in_)
    )


def _list_sides(rule: LinkRule) -> Iterator[LinkSide]:
    yield from (side for side in (rule.left, rule.right) if side is not None)


def _list_kinds(rule: LinkRule) -> Iterator[str]:
    yield from rule.ids or ()
    yield from (side.id for side in _list_sides(rule))


def _has_common_identifier(
    first: Sequence[LinkSide], second: Sequence[LinkSide]
) -> bool:
    return any(
        (one.adapter, one.id) == (other.adapter, other.id)
        and (one.role == other.role or None in {one.role, other.role})
        for one in first
        for other in second
    )
