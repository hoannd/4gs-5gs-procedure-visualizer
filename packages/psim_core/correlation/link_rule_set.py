"""Link rules that S5 reads, with their revision (SAD C.6.2)."""

from dataclasses import dataclass
from typing import Final

from psim_core.model import LinkRules, MessageRecord
from psim_core.model.errors import InputDataError
from psim_core.model.link_rules import (
    LinkMatch,
    LinkRule,
    LinkRuleKind,
    LinkSide,
)
from psim_core.model.message_record import MessageIdentifier

_PERMANENT_MATCH: Final = (LinkMatch.VALUE,)


@dataclass(frozen=True, slots=True)
class LinkRuleSet:
    """All files of `content/adapters/correlation/`.

    In R0 a trace has one UE, so no rule must join two UE Contexts. The rules
    only tell which identifiers are permanent: an identifier that is equal by
    its value alone, with no address and no scope, names the subscriber.
    """

    link_rules_rev: str
    files: tuple[LinkRules, ...]

    def check(self) -> None:
        """Refuse a rule that this version cannot obey.

        Raises:
            InputDataError: There is no rule, or a rule is of a kind that
                arrives with R1.
        """
        rules = self._list_rules()
        if not rules:
            raise InputDataError("the content has no link rule")
        for rule in rules:
            if (
                rule.kind is not LinkRuleKind.SHARED_VALUE
                or rule.match != _PERMANENT_MATCH
            ):
                raise InputDataError(
                    f"link rule {rule.rule}: only shared_value with match "
                    "[value] is available, the other kinds arrive with R1"
                )

    def list_permanent_groups(
        self, record: MessageRecord, identifier: MessageIdentifier
    ) -> list[str]:
        """Return the rules for which the identifier is a permanent one."""
        return [
            rule.rule
            for rule in self._list_rules()
            if any(
                side is not None and _is_side(side, record, identifier)
                for side in (rule.left, rule.right)
            )
        ]

    def _list_rules(self) -> list[LinkRule]:
        return [rule for file in self.files for rule in file.root]


def _is_side(
    side: LinkSide, record: MessageRecord, identifier: MessageIdentifier
) -> bool:
    return (
        side.adapter == record.protocol
        and side.id == identifier.kind
        and side.role in {None, identifier.role}
        and (side.in_ is None or record.msg_type in side.in_)
    )
