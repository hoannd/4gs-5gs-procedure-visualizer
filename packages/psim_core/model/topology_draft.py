"""The draft of a Topology Map that S2 suggests (C.2.3)."""

from enum import StrEnum
from typing import Final, Self

from psim_core.model.content_values import Text
from psim_core.model.contract import (
    Contract,
    Count,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.decode_manifest import EngineRev
from psim_core.model.identifiers import ConfigRev, TraceId, compute_json_rev
from psim_core.model.topology_map import NodeType

# Raise it when the code gives another draft for the same rules and trace.
TOPOLOGY_DRAFT_REV: Final = 2


class SuggestionState(StrEnum):
    """Whether the trace decides the type of a node."""

    SUGGESTED = "suggested"
    # One address with several functions, or a node in between.
    SEVERAL_TYPES = "several_types"
    # The node sends on what it receives, such as a DRA or an SCP.
    RELAY = "relay"
    # The trace leaves a choice between the types of the hints.
    UNCERTAIN = "uncertain"
    NO_HINT = "no_hint"


class ObservedHint(Contract):
    """One rule that fits the node."""

    types: NonEmptyTuple[NodeType]
    reason: Text
    # Messages, or connections for a rule about connections.
    observations: Count
    # The node is on both ends of these messages, so the hint does not count.
    is_relayed: bool


class NodeSuggestion(Contract):
    """One address of the trace. A person confirms the type or gives it."""

    address: str
    state: SuggestionState
    # Only in the state `suggested`.
    type: Omittable[NodeType] = None
    hints: tuple[ObservedHint, ...]


class TopologyDraftInputs(Contract):
    """All inputs that change the draft."""

    trace_id: TraceId
    # The report of the same pass has the version of Wireshark.
    probe_key: ConfigRev
    rules_rev: ConfigRev
    draft_rev: EngineRev

    @classmethod
    def build(cls, trace_id: str, probe_key: str, rules_rev: str) -> Self:
        """Return the inputs of a draft that this program makes."""
        return cls(
            trace_id=trace_id,
            probe_key=probe_key,
            rules_rev=rules_rev,
            draft_rev=TOPOLOGY_DRAFT_REV,
        )

    def compute_key(self) -> str:
        """Return the key of the draft."""
        return compute_json_rev(self.model_dump(mode="json"))


class TopologyDraft(Contract):
    """The file `topology-draft.json`. It is not a Topology Map yet."""

    schema_version: FirstVersion
    inputs: TopologyDraftInputs
    # The nodes that need a person are first (E.5.1).
    nodes: tuple[NodeSuggestion, ...]
    # Each type that the rules know, for a person who gives a type. A draft
    # of revision 1 has none.
    known_types: tuple[NodeType, ...] = ()
