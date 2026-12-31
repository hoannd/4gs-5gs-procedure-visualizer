"""TLS traffic that nobody can read, for phase 5 of the Binder (C.8.2)."""

from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass

from psim_core.model import TopologyMap
from psim_core.model.evidence_pack import HiddenConnection
from psim_core.model.run_records import TLSActivity, TLSConnectionReport


@dataclass(frozen=True, slots=True)
class HiddenTraffic:
    """Records between two nodes. Their messages have no known border."""

    interface: str
    connection: HiddenConnection
    # A code of table E4-6.
    reason: str


def find_hidden_traffic(
    connections: Iterable[TLSConnectionReport],
    topology: TopologyMap,
    first_ts: int,
    last_ts: int,
) -> Iterator[HiddenTraffic]:
    """Yield the connections with unread data between the two times."""
    nodes = {
        address: node.name
        for node in topology.nodes
        for address in node.addresses
    }
    for connection in connections:
        client, server = (
            # A map can give one port to a node, when several share an address.
            nodes.get(end) or nodes.get(_drop_port(end))
            for end in (connection.client, connection.server)
        )
        activity = [
            item
            for item in connection.activity or ()
            if item.first_ts <= last_ts and item.last_ts >= first_ts
        ]
        if (
            connection.reason is not None
            and connection.interface is not None
            and client is not None
            and server is not None
            and activity
        ):
            yield HiddenTraffic(
                connection.interface,
                _describe(connection, activity, client, server),
                connection.reason.value,
            )


def _describe(
    connection: TLSConnectionReport,
    activity: Sequence[TLSActivity],
    client: str,
    server: str,
) -> HiddenConnection:
    optional = {
        "server_name": connection.sni,
        "version": connection.version,
        "records": _add_up(item.records for item in activity),
        "size": _add_up(item.size for item in activity),
    }
    # A field of the contract without a value must stay out.
    return HiddenConnection(client=client, server=server).model_copy(
        update={k: v for k, v in optional.items() if v is not None}
    )


def _add_up(numbers: Iterable[int | None]) -> int | None:
    """Return the sum, or None when a number is not known."""
    known = list(numbers)
    return None if None in known else sum(filter(None, known))


def _drop_port(endpoint: str) -> str:
    return endpoint.rpartition(":")[0].strip("[]")
