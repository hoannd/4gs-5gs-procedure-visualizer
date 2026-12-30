"""Links by time alone, for messages with no identifier (SAD C.6.3).

They come after all strong links. They never join two UE Contexts.
"""

from collections.abc import Mapping, Sequence

from psim_core.correlation.link_rule_set import LinkRuleSet
from psim_core.correlation.message_groups import MessageUnit
from psim_core.model import MessageKey
from psim_core.model.link_rules import LinkRuleKind


def find_weak_links(
    units: Sequence[MessageUnit],
    owners: Mapping[MessageKey, MessageKey],
    rules: LinkRuleSet,
) -> dict[MessageKey, LinkRuleKind]:
    """Find the messages that the only UE of the trace caused.

    A node that asks for something soon after a message of the UE does it for
    this UE. With a second UE in the trace, nobody can tell which one it was,
    so there is no link.

    Args:
        units: All units, in the order of the trace.
        owners: The context of each message with a strong link.
        rules: Those of kind `adjacent` name the messages and the time.

    Returns:
        How each message came to the UE. An answer goes with its request.
    """
    if len(set(owners.values())) != 1:
        return {}
    # When each node last sent or got a message of the UE.
    last_seen: dict[str | None, int] = {}
    found: dict[MessageKey, LinkRuleKind] = {}
    for unit in units:
        outer = unit.records[0]
        if unit.key in owners:
            last_seen[outer.src_node or outer.src_ip] = unit.ts
            last_seen[outer.dst_node or outer.dst_ip] = unit.ts
            continue
        if unit.names_many_ues:
            continue
        if unit.request_key in found:
            link = LinkRuleKind.REQUEST_RESPONSE
        else:
            cause = last_seen.get(outer.src_node or outer.src_ip)
            reach = rules.get_reach(outer)
            if cause is None or reach is None or unit.ts - cause > reach:
                continue
            link = LinkRuleKind.ADJACENT
        found |= {record.key: link for record in unit.records}
    return found
