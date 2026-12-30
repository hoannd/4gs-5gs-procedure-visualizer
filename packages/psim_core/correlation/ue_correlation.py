"""Correlation of a trace with any number of UEs (SAD C.6.3)."""

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from psim_core.correlation.identity_graph import IdentityGraph, LinkEvent
from psim_core.correlation.link_rule_set import Handle, LinkRuleSet
from psim_core.correlation.message_groups import MessageUnit, list_units
from psim_core.correlation.weak_links import find_weak_links
from psim_core.model import MessageKey, MessageRecord, UEContext
from psim_core.model.catalog import UEIdentifier
from psim_core.model.link_rules import LinkRuleKind, LinkStrength
from psim_core.model.message_record import MessageFlag, MessageIdentifier
from psim_core.model.run_records import CorrelationCounts
from psim_core.model.timeline import TimelineEntry

# An identifier in one message.
type _IdentifierKey = tuple[MessageKey, MessageIdentifier]


@dataclass(frozen=True, slots=True)
class Correlation:
    """What S5 found in one Message Index."""

    contexts: tuple[UEContext, ...]
    timeline: tuple[TimelineEntry, ...]
    quality: CorrelationCounts


@dataclass(slots=True)
class _History:
    """What happened to one UE Context, in the form of its fields."""

    merges: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)


def correlate_messages(
    records: Sequence[MessageRecord], rules: LinkRuleSet, correlation_rev: str
) -> Correlation:
    """Give each message to the UE that its identifiers name.

    The order of `records` has no effect on the result. A copy of a message
    from another capture point is not in it.

    Args:
        records: The Message Index.
        rules: They tell which identifiers two messages must share.
        correlation_rev: The run that the result belongs to.
    """
    ordered = sorted(
        (record for record in records if record.dup_of is None),
        key=lambda r: (r.ts, r.frame, r.sub),
    )
    units = list_units(ordered)
    graph, links, lifetimes = _build_graph(units, rules)
    owners = {
        record.key: graph.find(unit.key)
        for unit in units
        if not unit.names_many_ues and graph.has_handle(unit.key)
        for record in unit.records
    }
    weak_links = find_weak_links(units, owners, rules)
    # With a weak link, the trace has one UE.
    owners |= dict.fromkeys(weak_links, next(iter(owners.values()), ""))
    members: dict[MessageKey, list[MessageRecord]] = {}
    for record in ordered:
        if record.key in owners:
            members.setdefault(owners[record.key], []).append(record)
    # The first message of a UE gives the UE its number.
    prefix = f"ue-{correlation_rev.removeprefix('cr-')}"
    ue_ids = {
        root: f"{prefix}-{number}" for number, root in enumerate(members, 1)
    }
    histories: defaultdict[MessageKey, _History] = defaultdict(_History)
    for event in graph.merges:
        histories[graph.find(event.first)].merges.append(
            _describe(event, event.second)
        )
    conflicts = _list_conflicts(graph)
    for event in conflicts:
        # One message can name two subscribers, so both ends can be one UE.
        ends = {(event.first, event.second), (event.second, event.first)}
        for own, other in ends:
            histories[own].conflicts.append(_describe(event, ue_ids[other]))
    contexts = tuple(
        _build_context(
            ue_ids[root],
            correlation_rev,
            found,
            histories[root],
            lifetimes,
        )
        for root, found in members.items()
    )
    return Correlation(
        contexts,
        tuple(
            _build_entry(record.key, owners, ue_ids, links, weak_links)
            for record in ordered
        ),
        # The last two numbers are not in the first version of the schema,
        # which allows more of them.
        CorrelationCounts.model_validate(
            {
                "contexts": len(contexts),
                "orphan_messages": sum(
                    1
                    for record in ordered
                    if record.ids
                    and MessageFlag.MULTI_UE not in record.flags
                    and not (
                        record.key in owners
                        and graph.has_subscriber(owners[record.key])
                    )
                ),
                "correlation_conflicts": len(conflicts),
                "node_messages": len(ordered) - len(owners),
                "weak_links": len(weak_links),
            }
        ),
    )


def _build_graph(
    units: Sequence[MessageUnit], rules: LinkRuleSet
) -> tuple[
    IdentityGraph, dict[MessageKey, LinkRuleKind], dict[_IdentifierKey, int]
]:
    """Add all units, and end the values that they end.

    Returns:
        The graph, how each message came to its UE, and the lifetime of each
        identifier that does not have its value in the first one.
    """
    units_by_key = {unit.key: unit for unit in units}
    graph = IdentityGraph(rules.replaced_kinds)
    links: dict[MessageKey, LinkRuleKind] = {}
    lifetimes: dict[_IdentifierKey, int] = {}
    for unit in units:
        graph.move_to(unit.ts)
        if unit.names_many_ues:
            # It joins nothing, but it can end the numbers that it lists.
            _end_values(graph, unit, None, rules)
            continue
        handles = _list_handles(unit, rules)
        links |= _add_unit(graph, unit, handles)
        for key, handle in handles:
            number = graph.get_lifetime_number(handle)
            # Nearly all values have one lifetime, so only the others count.
            if number:
                lifetimes[key, handle.identifier] = number
        request = units_by_key.get(unit.request_key or "")
        _end_values(graph, unit, request, rules)
    return graph, links, lifetimes


def _end_values(
    graph: IdentityGraph,
    unit: MessageUnit,
    request: MessageUnit | None,
    rules: LinkRuleSet,
) -> None:
    """Obey the rules of kind `expire` and `replace` for one unit."""
    endings = [
        ending
        for record in unit.records
        for ending in rules.list_endings(record)
    ]
    if not endings:
        return
    named = [
        handle
        for source in (unit, request)
        if source is not None
        for _, handle in _list_handles(source, rules)
    ]
    for ending in endings:
        if ending.keeps_newest:
            graph.keep_newest_value(unit.key, ending)
        else:
            graph.end_values(named, ending)


def _list_handles(
    unit: MessageUnit, rules: LinkRuleSet
) -> list[tuple[MessageKey, Handle]]:
    return [
        (record.key, handle)
        for record in unit.records
        for handle in rules.list_handles(record)
    ]


def _add_unit(
    graph: IdentityGraph,
    unit: MessageUnit,
    handles: Sequence[tuple[MessageKey, Handle]],
) -> dict[MessageKey, LinkRuleKind]:
    """Add a unit with its links, the strongest one first.

    Returns:
        How each message of the unit came to its UE.
    """
    graph.add_unit(unit.key)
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
    others = [item for item in handles if not item[1].is_permanent]
    # A number that this message gives can be the old number of another UE.
    # So all other links tell the UE first.
    add([item for item in others if not item[1].is_assigned])
    add([item for item in others if item[1].is_assigned])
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
    weak_links: Mapping[MessageKey, LinkRuleKind],
) -> TimelineEntry:
    if key not in owners:
        return TimelineEntry(message_key=key)
    return TimelineEntry(
        message_key=key,
        ue_id=ue_ids[owners[key]],
        link=weak_links.get(key) or links[key],
        strength=(
            LinkStrength.WEAK if key in weak_links else LinkStrength.STRONG
        ),
    )


def _build_context(
    ue_id: str,
    correlation_rev: str,
    members: Sequence[MessageRecord],
    history: _History,
    lifetimes: Mapping[_IdentifierKey, int],
) -> UEContext:
    identifiers: dict[tuple[str, str, str | None, int], UEIdentifier] = {}
    for record in members:
        for item in record.ids:
            number = lifetimes.get((record.key, item), 0)
            key = (item.kind, item.value, item.scope, number)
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
        merged_from=tuple(history.merges),
        conflicts=tuple(history.conflicts),
    )
