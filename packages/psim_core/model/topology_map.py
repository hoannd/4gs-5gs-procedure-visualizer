"""Topology Map: from an address to the name of a node (Z.2.7)."""

from typing import Annotated, Final

from pydantic import Field

from psim_core.model.contract import (
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
    UniqueNonEmptyTuple,
    UniqueSeveralTuple,
)
from psim_core.model.identifiers import TraceId, compute_json_rev

_IPV4: Final = r"^[0-9]{1,3}(\.[0-9]{1,3}){3}(:[0-9]{1,5})?$"
_IPV6: Final = r"^[0-9a-f]*:[0-9a-f:]+$"
_IPV6_WITH_PORT: Final = r"^\[[0-9a-f:]+\](:[0-9]{1,5})?$"

NodeType = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*$")]
NodeAddress = (
    Annotated[str, Field(pattern=_IPV4)]
    | Annotated[str, Field(pattern=_IPV6)]
    | Annotated[str, Field(pattern=_IPV6_WITH_PORT)]
)


class TopologyNode(Contract):
    """One node with one or more functions."""

    name: Annotated[str, Field(min_length=1)]
    type: NodeType | UniqueSeveralTuple[NodeType]
    group: Omittable[str] = None
    addresses: UniqueNonEmptyTuple[NodeAddress]


class TopologyMap(Contract):
    """The Topology Map of a trace, and the file `topology.json`."""

    schema_version: FirstVersion
    trace: TraceId
    nodes: NonEmptyTuple[TopologyNode]

    def compute_rev(self) -> str:
        """Return `topology_rev`. Comments and key order do not change it."""
        return compute_json_rev(self.model_dump(mode="json"))
