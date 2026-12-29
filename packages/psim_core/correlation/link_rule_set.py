"""Link rules that S5 reads, with their revision (SAD C.6.2)."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from enum import Flag, auto
from functools import cached_property
from typing import Final, NamedTuple

from psim_core.model import LinkRules, MessageRecord
from psim_core.model.errors import InputDataError
from psim_core.model.link_rules import (
    LinkMatch,
    LinkRule,
    LinkRuleKind,
    LinkSide,
    LinkStrength,
)
from psim_core.model.message_record import MessageIdentifier

_AVAILABLE_KINDS: Final = (LinkRuleKind.ADDRESSED, LinkRuleKind.SHARED_VALUE)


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

    @property
    def key(self) -> tuple[str, str, str | None]:
        """What must be equal."""
        return self.space, self.value, self.scope


@dataclass(frozen=True)
class LinkRuleSet:
    """All files of `content/adapters/correlation/`."""

    link_rules_rev: str
    files: tuple[LinkRules, ...]

    def check(self) -> None:
        """Refuse a rule that this version cannot obey.

        Raises:
            InputDataError: There is no rule, two rules have one name, or a
                rule is of a kind that arrives later.
        """
        if not self._rules:
            raise InputDataError("the content has no link rule")
        names = set()
        for rule in self._rules:
            if rule.rule in names:
                raise InputDataError(f"two link rules are named {rule.rule}")
            names.add(rule.rule)
            if (
                rule.kind not in _AVAILABLE_KINDS
                or rule.strength is not LinkStrength.STRONG
            ):
                raise InputDataError(
                    f"link rule {rule.rule}: only strong rules of the kinds "
                    f"{' and '.join(_AVAILABLE_KINDS)} are available"
                )

    def list_handles(self, record: MessageRecord) -> list[Handle]:
        """Return the identifiers that a rule can compare.

        The permanent ones come first, then the others in the order of the
        rules.
        """
        found: dict[tuple[object, ...], Handle] = {}
        for rule in self._rules:
            for identifier in record.ids:
                handle = self._build_handle(rule, record, identifier)
                if handle is not None:
                    # The rules for one subscriber give one handle.
                    found.setdefault((handle.key, handle.side), handle)
        return sorted(found.values(), key=lambda item: not item.is_permanent)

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
        )

    @cached_property
    def _rules(self) -> tuple[LinkRule, ...]:
        return tuple(rule for file in self.files for rule in file.root)

    @cached_property
    def _subscriber_spaces(self) -> dict[str, str]:
        """Join the permanent rules that have a side in common.

        IMSI in NAS, GTPv2-C and Diameter is one kind of value, although each
        rule names only two of the three.
        """
        groups: list[tuple[list[str], list[LinkSide]]] = []
        for rule in self._rules:
            if not rule.permanent:
                continue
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


def _has_common_identifier(
    first: Sequence[LinkSide], second: Sequence[LinkSide]
) -> bool:
    return any(
        (one.adapter, one.id) == (other.adapter, other.id)
        and (one.role == other.role or None in {one.role, other.role})
        for one in first
        for other in second
    )
