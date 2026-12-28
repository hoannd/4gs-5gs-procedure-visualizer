"""Correlation of a trace with one UE (the R0 version of SAD C.6.3)."""

from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

from psim_core.correlation.link_rule_set import LinkRuleSet
from psim_core.correlation.message_groups import MessageGroups
from psim_core.model import MessageRecord, UEContext
from psim_core.model.catalog import UEIdentifier
from psim_core.model.errors import InputDataError
from psim_core.model.link_rules import LinkRuleKind, LinkStrength
from psim_core.model.message_record import MessageFlag
from psim_core.model.run_records import CorrelationCounts
from psim_core.model.timeline import TimelineEntry


@dataclass(frozen=True, slots=True)
class Correlation:
    """What S5 found in one Message Index."""

    contexts: tuple[UEContext, ...]
    timeline: tuple[TimelineEntry, ...]
    quality: CorrelationCounts


def correlate_single_ue(
    records: Sequence[MessageRecord], rules: LinkRuleSet, correlation_rev: str
) -> Correlation:
    """Give each message with an identifier, and its group, to one UE.

    Args:
        records: The Message Index in the order of the trace.
        rules: They tell which identifiers name a subscriber.
        correlation_rev: The run that the result belongs to.

    Raises:
        InputDataError: The trace has two subscribers.
    """
    ordered = sorted(records, key=lambda r: (r.ts, r.frame, r.sub))
    named = [
        r for r in ordered if r.ids and MessageFlag.MULTI_UE not in r.flags
    ]
    has_subscriber = _check_one_subscriber(named, rules)
    groups = MessageGroups(ordered)
    linked = {groups.find(record.key) for record in named}
    nested = {groups.find_nested(record.key) for record in named}
    ue_id = f"ue-{correlation_rev.removeprefix('cr-')}-1"
    timeline = []
    members = []
    for record in ordered:
        if (
            groups.find(record.key) not in linked
            or MessageFlag.MULTI_UE in record.flags
        ):
            timeline.append(TimelineEntry(message_key=record.key))
            continue
        members.append(record)
        is_same_message = groups.find_nested(record.key) in nested
        timeline.append(
            TimelineEntry(
                message_key=record.key,
                ue_id=ue_id,
                link=(
                    LinkRuleKind.SAME_MESSAGE
                    if is_same_message
                    else LinkRuleKind.REQUEST_RESPONSE
                ),
                strength=LinkStrength.STRONG,
            )
        )
    contexts = (
        (_build_context(ue_id, correlation_rev, members),) if members else ()
    )
    return Correlation(
        contexts,
        tuple(timeline),
        CorrelationCounts(
            contexts=len(contexts),
            # A UE without a permanent identifier leaves its messages alone.
            orphan_messages=0 if has_subscriber else len(named),
            correlation_conflicts=0,
        ),
    )


def _check_one_subscriber(
    records: Sequence[MessageRecord], rules: LinkRuleSet
) -> bool:
    values: defaultdict[str, set[str]] = defaultdict(set)
    for record in records:
        for identifier in record.ids:
            for group in rules.list_permanent_groups(record, identifier):
                values[group].add(identifier.value)
    for group, found in sorted(values.items()):
        if len(found) > 1:
            # The message never has the values themselves.
            raise InputDataError(
                f"link rule {group} finds {len(found)} subscribers in the "
                "trace, and more than one UE arrives with R1"
            )
    return bool(values)


def _build_context(
    ue_id: str, correlation_rev: str, members: Sequence[MessageRecord]
) -> UEContext:
    identifiers: dict[tuple[str, str, str | None], UEIdentifier] = {}
    for record in members:
        for item in record.ids:
            key = (item.kind, item.value, item.scope)
            known = identifiers.get(key)
            identifiers[key] = (
                known.model_copy(update={"valid_to": record.ts})
                if known
                else UEIdentifier(
                    kind=item.kind,
                    value=item.value,
                    scope=item.scope,
                    valid_from=record.ts,
                    valid_to=record.ts,
                    evidence_key=record.key,
                )
            )
    interfaces = Counter(r.interface for r in members if r.interface)
    return UEContext(
        ue_id=ue_id,
        correlation_rev=correlation_rev,
        identifiers=tuple(identifiers.values()),
        first_ts=members[0].ts,
        last_ts=members[-1].ts,
        interfaces=dict(sorted(interfaces.items())),
    )
