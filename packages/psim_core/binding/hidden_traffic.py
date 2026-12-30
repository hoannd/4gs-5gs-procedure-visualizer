"""TLS traffic that nobody can read, for phase 5 of the Binder (C.8.2)."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from psim_core.model import TopologyMap
from psim_core.model.run_records import TLSConnectionReport


@dataclass(frozen=True, slots=True)
class HiddenTraffic:
    """Records between two nodes. Their messages have no known border."""

    interface: str
    client: str
    server: str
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
        if (
            connection.reason is not None
            and connection.interface is not None
            and client is not None
            and server is not None
            and any(
                item.first_ts <= last_ts and item.last_ts >= first_ts
                for item in connection.activity or ()
            )
        ):
            yield HiddenTraffic(
                connection.interface, client, server, connection.reason.value
            )


def _drop_port(endpoint: str) -> str:
    return endpoint.rpartition(":")[0].strip("[]")
