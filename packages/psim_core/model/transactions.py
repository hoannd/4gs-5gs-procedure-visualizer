"""Requests and their answers in the messages of a trace (SAD C.6.2)."""

from collections.abc import Iterable, Mapping

from psim_core.model.identifiers import MessageKey
from psim_core.model.message_record import MessageRecord
from psim_core.model.vocabulary import MessageKind

# The protocol, the two ends and the number of a transaction.
type _Transaction = tuple[object, ...]


def map_requests(
    records: Iterable[MessageRecord],
) -> Mapping[MessageKey, MessageRecord]:
    """Return the request of each answer, by the key of the answer.

    A sequence number comes back after some time, so an answer belongs to
    the last request with its number.

    Args:
        records: The messages in the order of the trace.
    """
    requests: dict[_Transaction, MessageRecord] = {}
    found: dict[MessageKey, MessageRecord] = {}
    for record in records:
        # The transaction of a nested message is unique for its UE only.
        if record.txn is None or record.parent_sub is not None:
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
                found[record.key] = request
    return found
