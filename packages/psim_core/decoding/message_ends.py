"""Find the two nodes and the interface of a message (C.5.5)."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Final

from psim_core.model.content_files import InterfaceRule
from psim_core.model.message_record import Transport
from psim_core.model.topology_map import TopologyMap, TopologyNode

# The UE is not on the network, so the Topology Map does not have it. It is
# the other end of a message that a node of the network only forwards.
UE_NODE: Final = "ue"


@dataclass(frozen=True, slots=True)
class PDUCarrier:
    """What the layers below a PDU say about it."""

    ts: int
    capture_point: int | None
    src_ip: str | None
    dst_ip: str | None
    src_port: int | None
    dst_port: int | None
    transport: Transport
    is_truncated: bool = False
    is_retransmission: bool = False

    @property
    def sender(self) -> str | None:
        """Address and port of the end that sent the PDU."""
        if self.src_ip is None:
            return None
        return _format_endpoint(self.src_ip, self.src_port)

    @property
    def connection(self) -> str | None:
        """Name of the connection, the same in both directions."""
        if self.src_ip is None or self.dst_ip is None:
            return None
        ends = sorted(
            _format_endpoint(address, port)
            for address, port in (
                (self.src_ip, self.src_port),
                (self.dst_ip, self.dst_port),
            )
        )
        return f"{self.transport}:{'-'.join(ends)}"


@dataclass(frozen=True, slots=True)
class MessageEnds:
    """The nodes of a message. A node that nobody described is None."""

    source: TopologyNode | None
    destination: TopologyNode | None
    interface: str | None


class MessageEndsFinder:
    """Look up addresses in the Topology Map and pairs in the rules."""

    def __init__(
        self, topology: TopologyMap, interfaces: Sequence[InterfaceRule]
    ) -> None:
        """Take the map of one trace and the rules in their order."""
        self._nodes = {
            address: node
            for node in topology.nodes
            for address in node.addresses
        }
        self._ue = TopologyNode(
            name=UE_NODE,
            type=UE_NODE,
            addresses=("0.0.0.0",),  # noqa: S104
        )
        self._interfaces = interfaces
        # A trace has many messages between few types of nodes.
        self._known: dict[
            tuple[tuple[str, ...], tuple[str, ...]], str | None
        ] = {}

    def find(self, carrier: PDUCarrier) -> MessageEnds:
        """Return the nodes that have the addresses of the frame."""
        return self._join(
            self._find_node(carrier.src_ip, carrier.src_port),
            self._find_node(carrier.dst_ip, carrier.dst_port),
        )

    def move_to_ue(self, ends: MessageEnds, *, is_uplink: bool) -> MessageEnds:
        """Put the UE in the place of the radio node."""
        if is_uplink:
            return self._join(self._ue, ends.destination)
        return self._join(ends.source, self._ue)

    def _join(
        self, source: TopologyNode | None, destination: TopologyNode | None
    ) -> MessageEnds:
        if source is None or destination is None:
            return MessageEnds(source, destination, None)
        types = (list_node_types(source), list_node_types(destination))
        if types not in self._known:
            self._known[types] = self._find_interface(*types)
        return MessageEnds(source, destination, self._known[types])

    def _find_interface(
        self, sources: Sequence[str], destinations: Sequence[str]
    ) -> str | None:
        """Return the interface of the first rule that joins two types."""
        for rule in self._interfaces:
            if any(
                rule.joins(left, right)
                for left in sources
                for right in destinations
            ):
                return rule.interface
        return None

    def _find_node(
        self, address: str | None, port: int | None
    ) -> TopologyNode | None:
        if address is None:
            return None
        # A map can give one port to a node, when several share an address.
        return self._nodes.get(_format_endpoint(address, port)) or (
            self._nodes.get(address)
        )


def list_node_types(node: TopologyNode) -> tuple[str, ...]:
    """Return the functions of a node."""
    return (node.type,) if isinstance(node.type, str) else node.type


def _format_endpoint(address: str, port: int | None) -> str:
    if port is None:
        return address
    return f"[{address}]:{port}" if ":" in address else f"{address}:{port}"
