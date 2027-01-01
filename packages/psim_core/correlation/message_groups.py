"""Messages that belong together without any identifier (SAD C.6.2)."""

from collections.abc import Sequence
from dataclasses import dataclass

from psim_core.model import MessageKey, MessageRecord
from psim_core.model.message_record import MessageFlag
from psim_core.model.transactions import map_requests


@dataclass(frozen=True, slots=True)
class MessageUnit:
    """A message with all messages inside it, in the order of the trace."""

    records: tuple[MessageRecord, ...]
    # The unit with the request that this one answers.
    request_key: MessageKey | None = None
    # A message about many UEs, such as a reset. It belongs to its nodes.
    names_many_ues: bool = False

    @property
    def key(self) -> MessageKey:
        """The key of the first message names the unit."""
        return self.records[0].key

    @property
    def ts(self) -> int:
        """The time of the outer message."""
        return self.records[0].ts


def list_units(records: Sequence[MessageRecord]) -> list[MessageUnit]:
    """Group the messages of a trace by their outer message.

    A message about many UEs is a unit of its own, which joins nothing.

    Args:
        records: The messages in the order of the trace.
    """
    of_one_ue = {
        record.key: record
        for record in records
        if MessageFlag.MULTI_UE not in record.flags
    }
    outer_keys = {key: _find_outer(key, of_one_ue) for key in of_one_ue}
    members: dict[MessageKey, list[MessageRecord]] = {}
    for key, record in of_one_ue.items():
        members.setdefault(outer_keys[key], []).append(record)
    requests = map_requests(of_one_ue.values())
    units = [
        MessageUnit((record,), names_many_ues=True)
        for record in records
        if record.key not in of_one_ue
    ]
    for outer_key, found in members.items():
        request = requests.get(outer_key)
        units.append(
            MessageUnit(
                tuple(found),
                None if request is None else members[request.key][0].key,
            )
        )
    places = {record.key: place for place, record in enumerate(records)}
    return sorted(units, key=lambda unit: places[unit.key])


def _find_outer(
    key: MessageKey, records: dict[MessageKey, MessageRecord]
) -> MessageKey:
    parent = records[key].parent_key
    while parent is not None and parent in records:
        key, parent = parent, records[parent].parent_key
    return key
