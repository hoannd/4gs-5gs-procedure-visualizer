"""Order of the instances of one variant, the best one first (SAD C.7.6)."""

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass

from psim_core.model import ProcedureInstance
from psim_core.model.scenario import BuiltVariant, MessageStep
from psim_core.model.vocabulary import OutcomeCategory


@dataclass(frozen=True, slots=True)
class RankedInstance:
    """An instance, its place in its variant, and the reasons for it."""

    instance: ProcedureInstance
    # From 1 in each variant.
    rank: int
    # Steps that will probably have a message. None without a scenario.
    expected_steps: int | None
    # Matched messages that the dissector read only in part.
    partial_messages: int


def estimate_bound_steps(
    scenario: BuiltVariant,
    instance: ProcedureInstance,
    interfaces: Collection[str],
) -> int:
    """Return how many steps will probably have a message that opens.

    S7 did not run yet, so this is an estimate: the steps on the interfaces
    that the trace has, without one step for each ciphered message.
    """
    visible = sum(
        isinstance(step, MessageStep)
        and step.match is not None
        and step.interface in interfaces
        for screen in scenario.screens
        for step in screen.steps
    )
    return max(0, visible - instance.ciphered_count)


def rank_instances(
    instances: Iterable[ProcedureInstance],
    expected_steps: Mapping[str, int],
    partial_messages: Mapping[str, int],
    wanted: OutcomeCategory = OutcomeCategory.SUCCESS,
) -> list[RankedInstance]:
    """Order the instances of each variant by the four criteria.

    Args:
        instances: The instances of one detection.
        expected_steps: The estimate for each instance with a scenario.
        partial_messages: Matched messages of an instance that the dissector
            read only in part. No entry means 0.
        wanted: The outcome that comes first.

    Returns:
        The variants in the order of their first instance, and in each
        variant the best instance first. Equal ones stay in trace order.
    """
    variants: dict[str, list[ProcedureInstance]] = {}
    for item in instances:
        variants.setdefault(item.variant_key, []).append(item)

    def get_key(item: ProcedureInstance) -> tuple[bool, int, float, int]:
        return (
            item.outcome.partition("::")[0] != wanted,
            -expected_steps.get(item.instance_id, 0),
            -item.confidence.score,
            partial_messages.get(item.instance_id, 0),
        )

    return [
        RankedInstance(
            instance=item,
            rank=rank,
            expected_steps=expected_steps.get(item.instance_id),
            partial_messages=partial_messages.get(item.instance_id, 0),
        )
        for group in variants.values()
        for rank, item in enumerate(sorted(group, key=get_key), start=1)
    ]
