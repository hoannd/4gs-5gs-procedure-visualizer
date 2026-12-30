"""Step matcher: can a message be the evidence of a step (SAD C.8.1)."""

from collections.abc import Iterable, Set
from enum import IntEnum

from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.scenario import BuiltLifeline, MessageStep, StepMatch


class MatchStrength(IntEnum):
    """Answer of the matcher. A weak match breaks the values of `where`."""

    NONE = 0
    WEAK = 1
    STRONG = 2


class StepMatcher:
    """Compare the messages of a trace with the steps of one variant.

    A lifeline gets a node with the first message that fits one of its
    steps. From then on it stands for this node only (phase 1 of C.8.2).
    """

    def __init__(
        self, lifelines: Iterable[BuiltLifeline], topology: TopologyMap
    ) -> None:
        """Take the lifelines of all screens and the nodes of the trace."""
        self._types = {line.key: line.type for line in lifelines}
        self._nodes: dict[str, Set[str]] = {
            node.name: (
                {node.type}
                if isinstance(node.type, str)
                else frozenset(node.type)
            )
            for node in topology.nodes
        }
        self._roles: dict[str, str] = {}

    def assign(self, step: MessageStep, record: MessageRecord) -> None:
        """Give the nodes of a matching message to the lifelines of a step."""
        for source, target in _list_hops(step):
            if self._fits(source, record.src_node) and self._fits(
                target, record.dst_node
            ):
                self._roles.setdefault(source, record.src_node or "")
                self._roles.setdefault(target, record.dst_node or "")
                return

    def is_inside_one_node(self, step: MessageStep) -> bool:
        """Tell whether one node has the functions of both ends."""
        ends = {self._types.get(step.from_), self._types.get(step.to)}
        return any(ends <= types for types in self._nodes.values())

    def match(
        self,
        step: MessageStep,
        record: MessageRecord,
        *,
        use_roles: bool = True,
    ) -> MatchStrength:
        """Compare the type, the values, the interface and the two ends.

        Args:
            step: The step of the scenario.
            record: The message of the trace.
            use_roles: Whether a lifeline stands for its node only. Without
                it, each node with the type of the lifeline fits.
        """
        if step.match is None or record.interface != step.interface:
            return MatchStrength.NONE
        if not self.joins(
            step, record.src_node, record.dst_node, use_roles=use_roles
        ):
            return MatchStrength.NONE
        return _match_type(step.match, record)

    def joins(
        self,
        step: MessageStep,
        source: str | None,
        target: str | None,
        *,
        use_roles: bool = True,
    ) -> bool:
        """Tell whether a message between two nodes has the way of the step."""
        return any(
            self._fits(first, source, use_roles=use_roles)
            and self._fits(last, target, use_roles=use_roles)
            for first, last in _list_hops(step)
        )

    def find_conflict(self, step: MessageStep, record: MessageRecord) -> str:
        """Return the lifeline that stands for another node already."""
        return next(
            lifeline
            for ends in _list_hops(step)
            for lifeline, node in zip(
                ends, (record.src_node, record.dst_node), strict=True
            )
            if not self._fits(lifeline, node)
        )

    def _fits(
        self, lifeline: str, node: str | None, *, use_roles: bool = True
    ) -> bool:
        if node is None:
            return False
        if use_roles and lifeline in self._roles:
            return self._roles[lifeline] == node
        # The UE is no node of the map: its name is its type (C.5.5).
        types = self._nodes.get(node, frozenset({node}))
        return self._types.get(lifeline) in types


def _list_hops(step: MessageStep) -> list[tuple[str, str]]:
    # A node in the middle, such as a proxy, gives a step two hops.
    via = (step.match.via if step.match else None) or ()
    return [
        (step.from_, step.to),
        *((step.from_, node) for node in via),
        *((node, step.to) for node in via),
    ]


def _match_type(match: StepMatch, record: MessageRecord) -> MatchStrength:
    if match.any is not None:
        return max(_match_type(choice, record) for choice in match.any)
    if record.msg_type != match.msg_type:
        return MatchStrength.NONE
    if record.meets(match.where or {}):
        return MatchStrength.STRONG
    return MatchStrength.WEAK
