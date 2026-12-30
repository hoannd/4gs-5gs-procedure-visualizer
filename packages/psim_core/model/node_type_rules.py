"""Rules for the draft of the Topology Map: the type of a node (C.2.3).

The names of protocols, fields and node types are data in
`content/adapters/topology/node-types.yaml`, so no code of the core has them
(SAD-PSIM-001, principle N5).
"""

import re
from collections.abc import Iterator, Mapping
from typing import Annotated, Final

from pydantic import AfterValidator, Field
from pydantic_core import PydanticCustomError

from psim_core.model.content_values import Text
from psim_core.model.contract import (
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.identifiers import compute_json_rev
from psim_core.model.protocol_adapter import FieldName
from psim_core.model.topology_map import NodeType

NODE_TYPE_RULES_FILE: Final = "adapters/topology/node-types.yaml"


def _check_pattern(text: str) -> str:
    try:
        re.compile(text)
    except re.PatternError as err:
        raise PydanticCustomError(
            "value_pattern", "not a regular expression"
        ) from err
    return text


# Each field must have a value that fits its pattern from start to end.
FieldPatterns = Annotated[
    Mapping[
        FieldName,
        Annotated[str, Field(min_length=1), AfterValidator(_check_pattern)],
    ],
    Field(min_length=1),
]


class NodeHint(Contract):
    """What one observation says about a node.

    Two types or more mean "one of these". Such a hint never decides.
    """

    types: NonEmptyTuple[NodeType]
    reason: Text


class ConnectionRule(Contract):
    """The two ends of a connection that carries a protocol."""

    field: FieldName
    client: Omittable[NodeHint] = None
    server: Omittable[NodeHint] = None
    # For both ends, when the trace does not show who opened the connection,
    # or when the opening says nothing.
    either: NodeHint


class DirectionRule(Contract):
    """The two ends of a message that has only one direction."""

    when: FieldPatterns
    sender: Omittable[NodeHint] = None
    receiver: Omittable[NodeHint] = None


class ChainRule(Contract):
    """A request that the node in the middle sends on to a third node."""

    when: FieldPatterns
    first: NodeHint
    middle: NodeHint
    last: NodeHint


class NodePair(Contract):
    """Hints for the two ends of a session."""

    sender: NodeHint
    receiver: NodeHint


class LoneSession(NodePair):
    """Hints that need the kind of network, not the type of the sender."""

    # The trace has the first field, and does not have the second one.
    present: FieldName
    absent: FieldName


class SessionRule(Contract):
    """A session between the control plane and the user plane."""

    when: FieldPatterns
    receiver_by_sender: Annotated[
        Mapping[NodeType, NodeHint], Field(min_length=1)
    ]
    # When no other rule gives the type of the sender.
    lone: LoneSession
    # When nothing decides.
    unknown: NodePair


class NodeTypeRules(Contract):
    """The file `content/adapters/topology/node-types.yaml`."""

    schema_version: FirstVersion
    connections: tuple[ConnectionRule, ...]
    messages: tuple[DirectionRule, ...]
    chains: tuple[ChainRule, ...]
    sessions: tuple[SessionRule, ...]

    def compute_rev(self) -> str:
        """Return the hash of the rules. Comments do not change it."""
        return compute_json_rev(self.model_dump(mode="json"))

    def list_fields(self) -> tuple[str, ...]:
        """Return each field that the rules read, once, in a fixed order."""
        return tuple(dict.fromkeys(self._iterate_fields()))

    def list_types(self) -> tuple[NodeType, ...]:
        """Return each node type that a hint names, once, from A to Z."""
        return tuple(
            sorted(
                {name for hint in self._iterate_hints() for name in hint.types}
            )
        )

    def _iterate_hints(self) -> Iterator[NodeHint]:
        for connection in self.connections:
            yield connection.either
            yield from filter(None, (connection.client, connection.server))
        for message in self.messages:
            yield from filter(None, (message.sender, message.receiver))
        for chain in self.chains:
            yield from (chain.first, chain.middle, chain.last)
        for session in self.sessions:
            yield from session.receiver_by_sender.values()
            for pair in (session.lone, session.unknown):
                yield from (pair.sender, pair.receiver)

    def _iterate_fields(self) -> Iterator[str]:
        for connection in self.connections:
            yield connection.field
        for conditions in (
            [rule.when for rule in self.messages],
            [rule.when for rule in self.chains],
            [rule.when for rule in self.sessions],
        ):
            for condition in conditions:
                yield from condition
        for session in self.sessions:
            yield session.lone.present
            yield session.lone.absent
