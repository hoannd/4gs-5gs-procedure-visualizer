"""Correlation of a trace with any number of UEs (SAD C.6.3)."""

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from psim_core.correlation.identity_graph import IdentityGraph, LinkEvent
from psim_core.correlation.link_rule_set import Handle, LinkRuleSet
from psim_core.correlation.message_groups import MessageUnit, list_units
from psim_core.model import MessageKey, MessageRecord, UEContext
from psim_core.model.catalog import UEIdentifier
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


def correlate_messages(
    records: Sequence[MessageRecord], rules: LinkRuleSet, correlation_rev: str
) -> Correlation:
    """Give each message to the UE that its identifiers name.

    The order of `records` has no effect on the result.

    Args:
        records: The Message Index.
        rules: They tell which identifiers two messages must share.
        correlation_rev: The run that the result belongs to.
    """
    ordered = sorted(records, key=lambda r: (r.ts, r.frame, r.sub))
    units = list_units(ordered)
    graph = IdentityGraph()
    links: dict[MessageKey, LinkRuleKind] = {}
    for unit in units:
        links |= _add_unit(graph, unit, rules)
    owners = {
        record.key: graph.find(unit.key)
        for unit in units
        if graph.has_handle(unit.key)
        for record in unit.records
    }
    members: dict[MessageKey, list[MessageRecord]] = {}
    for record in ordered:
        if record.key in owners:
            members.setdefault(owners[record.key], []).append(record)
    # The first message of a UE gives the UE its number.
    prefix = f"ue-{correlation_rev.removeprefix('cr-')}"
    ue_ids = {
        root: f"{prefix}-{number}" for number, root in enumerate(members, 1)
    }
    merges: defaultdict[MessageKey, list[str]] = defaultdict(list)
    for event in graph.merges:
        merges[graph.find(event.first)].append(_describe(event, event.second))
    conflicts = _list_conflicts(graph)
    refusals: defaultdict[MessageKey, list[str]] = defaultdict(list)
    for event in conflicts:
        # One message can name two subscribers, so both ends can be one UE.
        ends = {(event.first, event.second), (event.second, event.first)}
        for own, other in ends:
            refusals[own].append(_describe(event, ue_ids[other]))
    contexts = tuple(
        _build_context(
            ue_ids[root],
            correlation_rev,
            found,
            merged_from=merges[root],
            conflicts=refusals[root],
        )
        for root, found in members.items()
    )
    return Correlation(
        contexts,
        tuple(
            _build_entry(record.key, owners, ue_ids, links)
            for record in ordered
        ),
        CorrelationCounts(
            contexts=len(contexts),
            orphan_messages=sum(
                1
                for record in ordered
                if record.ids
                and MessageFlag.MULTI_UE not in record.flags
                and not graph.has_subscriber(owners.get(record.key, record.key))
            ),
            correlation_conflicts=len(conflicts),
        ),
    )


def _add_unit(
    graph: IdentityGraph, unit: MessageUnit, rules: LinkRuleSet
) -> dict[MessageKey, LinkRuleKind]:
    """Add a unit with its links, the strongest one first.

    Returns:
        How each message of the unit came to its UE.
    """
    graph.add_unit(unit.key)
    handles = [
        (record.key, handle)
        for record in unit.records
        for handle in rules.list_handles(record)
    ]
    found: dict[MessageKey, LinkRuleKind] = {}

    def add(items: Sequence[tuple[MessageKey, Handle]]) -> None:
        for key, handle in items:
            if graph.add_handle(unit.key, handle, key):
                found.setdefault(key, handle.kind)

    add([item for item in handles if item[1].is_permanent])
    if unit.request_key is not None:
        graph.link(
            unit.key,
            unit.request_key,
            LinkRuleKind.REQUEST_RESPONSE.value,
            unit.key,
        )
    add([item for item in handles if not item[1].is_permanent])
    default = (
        LinkRuleKind.SAME_MESSAGE if handles else LinkRuleKind.REQUEST_RESPONSE
    )
    return {
        record.key: found.get(record.key, default) for record in unit.records
    }


def _list_conflicts(graph: IdentityGraph) -> list[LinkEvent]:
    """Return each conflict once, with its first evidence.

    After a conflict, many messages can show the same one again.
    """
    found: dict[tuple[str, MessageKey, MessageKey], LinkEvent] = {}
    for event in graph.conflicts:
        first, second = graph.find(event.first), graph.find(event.second)
        found.setdefault(
            (event.rule, first, second),
            event._replace(first=first, second=second),
        )
    return list(found.values())


def _describe(event: LinkEvent, other: str) -> str:
    """Return the other context, the rule and the evidence, with no value."""
    return f"{other} {event.rule} {event.evidence_key}"


def _build_entry(
    key: MessageKey,
    owners: Mapping[MessageKey, MessageKey],
    ue_ids: Mapping[MessageKey, str],
    links: Mapping[MessageKey, LinkRuleKind],
) -> TimelineEntry:
    if key not in owners:
        return TimelineEntry(message_key=key)
    return TimelineEntry(
        message_key=key,
        ue_id=ue_ids[owners[key]],
        link=links[key],
        strength=LinkStrength.STRONG,
    )


def _build_context(
    ue_id: str,
    correlation_rev: str,
    members: Sequence[MessageRecord],
    *,
    merged_from: Sequence[str],
    conflicts: Sequence[str],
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
        merged_from=tuple(merged_from),
        conflicts=tuple(conflicts),
    )
