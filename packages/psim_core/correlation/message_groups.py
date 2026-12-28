"""Groups of messages that belong together without any identifier."""

from collections.abc import Iterable, Sequence

from psim_core.model import MessageKey, MessageRecord
from psim_core.model.vocabulary import MessageKind

# The two ends and the transaction of a request.
type _Transaction = tuple[object, ...]


class MessageGroups:
    """Union of messages: a message and its parent, a request and its answer.

    The groups come from the structure of the trace only. S5 then gives all
    messages of a group to the UE that one of them names.
    """

    def __init__(self, records: Sequence[MessageRecord]) -> None:
        """Group the messages of a trace, in the order of the trace."""
        self._roots: dict[MessageKey, MessageKey] = {
            record.key: record.key for record in records
        }
        self._nested: dict[MessageKey, MessageKey] = {}
        for record in records:
            parent = record.parent_key
            if parent is not None and parent in self._roots:
                self._join(record.key, parent)
        self._nested = {key: self.find(key) for key in self._roots}
        for request, answer in _list_answers(records):
            self._join(request.key, answer.key)

    def find(self, key: MessageKey) -> MessageKey:
        """Return the name of the group of a message."""
        root = key
        while self._roots[root] != root:
            root = self._roots[root]
        self._roots[key] = root
        return root

    def find_nested(self, key: MessageKey) -> MessageKey:
        """Return the name of the smaller group of one nested message."""
        return self._nested[key]

    def _join(self, first: MessageKey, second: MessageKey) -> None:
        self._roots[self.find(second)] = self.find(first)


def _list_answers(
    records: Iterable[MessageRecord],
) -> list[tuple[MessageRecord, MessageRecord]]:
    """Return each request with its answer.

    A sequence number comes back after some time, so an answer belongs to
    the last request with its number.
    """
    requests: dict[_Transaction, MessageRecord] = {}
    pairs = []
    for record in records:
        if record.txn is None:
            continue
        source = (record.src_ip, record.src_port)
        target = (record.dst_ip, record.dst_port)
        if record.kind is MessageKind.REQUEST:
            requests[record.protocol, source, target, record.txn] = record
        elif record.kind in {MessageKind.RESPONSE, MessageKind.REJECT}:
            request = requests.get(
                (record.protocol, target, source, record.txn)
            )
            if request is not None:
                pairs.append((request, record))
    return pairs
