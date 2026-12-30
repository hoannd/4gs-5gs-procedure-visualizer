"""Messages that belong to a node, and to no UE (SAD C.6.3)."""

from collections.abc import Iterable, Mapping

from psim_core.model import MessageKey, MessageRecord
from psim_core.model.timeline import TimelineEntry


def list_node_timelines(
    records: Mapping[MessageKey, MessageRecord],
    timeline: Iterable[TimelineEntry],
) -> dict[str, tuple[MessageKey, ...]]:
    """Return the messages of each node, in the order of the timeline.

    A message is in the timeline of both its ends. An end that the Topology
    Map does not name has its address in place of a name.

    Args:
        records: The Message Index, by message key.
        timeline: The UE Timeline of the same index.
    """
    found: dict[str, list[MessageKey]] = {}
    for entry in timeline:
        if entry.ue_id is not None:
            continue
        record = records[entry.message_key]
        ends = (
            record.src_node or record.src_ip,
            record.dst_node or record.dst_ip,
        )
        for node in dict.fromkeys(ends):
            if node is not None:
                found.setdefault(node, []).append(record.key)
    return {node: tuple(keys) for node, keys in sorted(found.items())}
