"""Procedure Instance of a closed candidate (SAD C.7.5 and C.7.7)."""

from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Final

from psim_core.detection.chain_finder import Chain
from psim_core.detection.hidden_messages import (
    is_on_absent_interface,
    list_ciphered_refs,
)
from psim_core.detection.signature_matcher import SUCCESS, Candidate
from psim_core.detection.ue_history import UEHistory
from psim_core.detection.variant_scores import score_variants
from psim_core.model import ProcedureInstance, UEContext
from psim_core.model.catalog import (
    InstanceConfidence,
    InterfaceCoverage,
    MatchedMessage,
    VariantScore,
)
from psim_core.model.link_rules import LinkStrength
from psim_core.model.signature import (
    MessageCondition,
    SignedVariant,
    SimpleSignature,
    VariantTest,
)
from psim_core.model.timeline import TimelineEntry
from psim_core.model.vocabulary import (
    CipherState,
    ClosingReason,
    InstanceOrigin,
)

# Table C7-5.
_COMPLETENESS_WEIGHT: Final = 0.4
_ENDING_WEIGHT: Final = 0.2
_CLASSIFICATION_WEIGHT: Final = 0.3
_LINKING_WEIGHT: Final = 0.1
_DIGITS: Final = 4
# Table C7-9, the worst one first.
_SEVERITY: Final = ("failure", "timeout", "incomplete", "late", "success")


@dataclass(frozen=True, slots=True)
class UEMessages:
    """One UE, its messages and states, and the links of the messages."""

    context: UEContext
    history: UEHistory
    timeline: Mapping[str, TimelineEntry]


def build_instance(
    instance_id: str,
    detection_rev: str,
    candidate: Candidate,
    ue: UEMessages,
    parent: str | None = None,
) -> ProcedureInstance:
    """Describe a candidate: its variant, its outcome and its confidence.

    Args:
        instance_id: The identifier of the new instance.
        detection_rev: The run that the instance belongs to.
        candidate: The messages that met the conditions.
        ue: The UE of these messages.
        parent: The instance of the chain that has this one, if any.
    """
    interfaces = ue.context.interfaces.keys()
    (best, score), *others = score_variants(candidate, interfaces, ue.history)
    # The chain names the variant of its parts, so no variant of the family
    # itself can ask for a message here.
    conditions = _list_wanted_conditions(
        candidate.signature, best if parent is None else None
    )
    linking = sum(
        ue.timeline[record.key].strength is LinkStrength.STRONG
        for _, record in candidate.messages
    ) / len(candidate.messages)
    t_start, t_end = candidate.start.ts, candidate.last.ts
    return ProcedureInstance(
        instance_id=instance_id,
        detection_rev=detection_rev,
        ue_id=ue.context.ue_id,
        family=candidate.signature.family,
        signature_id=best.signature,
        variant_key=best.variant,
        alternatives=tuple(
            VariantScore(
                variant_key=variant.variant, score=round(value, _DIGITS)
            )
            for variant, value in others
        ),
        outcome=_explain_outcome(candidate, interfaces),
        confidence=_weigh(
            _compute_completeness(candidate, conditions, ue),
            1.0 if candidate.closed_by is ClosingReason.END else 0.0,
            _compute_classification(score, others[0][1] if others else None),
            linking,
        ),
        t_start=t_start,
        t_end=t_end,
        message_keys=tuple(
            MatchedMessage(message_key=record.key, ref=ref)
            for ref, record in candidate.messages
        ),
        coverage=_build_coverage(candidate, conditions, interfaces),
        ciphered_count=_count_ciphered(ue, t_start, t_end),
        parent=parent,
        closed_by=candidate.closed_by,
        origin=InstanceOrigin.DETECTED,
    )


def build_parent(
    instance_id: str,
    chain: Chain,
    children: Sequence[ProcedureInstance],
    ue: UEMessages,
) -> ProcedureInstance:
    """Describe a chain by the instances that it has (SAD C.7.4).

    Args:
        instance_id: The identifier of the new instance.
        chain: The signature that found the chain.
        children: The instances of its parts, in their order.
        ue: The UE of these instances.
    """
    best, *others = chain.signature.variants
    # All conditions of a chain are met, so its variants are equal.
    classification = _compute_classification(1.0, 1.0 if others else None)
    completeness = min(item.confidence.completeness for item in children)
    linking = min(item.confidence.linking for item in children)
    # The worst part tells how the whole chain went (C.7.8).
    worst = min(children, key=_get_severity)
    t_start = min(item.t_start for item in children)
    t_end = max(item.t_end for item in children)
    messages = {
        message.message_key: message
        for item in reversed(children)
        for message in item.message_keys
    }
    order = sorted(messages, key=ue.history.get_place_of)
    present = {name for item in children for name in item.coverage.present}
    absent = {name for item in children for name in item.coverage.absent}
    return ProcedureInstance(
        instance_id=instance_id,
        detection_rev=worst.detection_rev,
        ue_id=ue.context.ue_id,
        family=chain.signature.family,
        signature_id=best.signature,
        variant_key=best.variant,
        alternatives=tuple(
            VariantScore(variant_key=variant.variant, score=1.0)
            for variant in others
        ),
        outcome=worst.outcome,
        confidence=_weigh(
            completeness, worst.confidence.ending, classification, linking
        ),
        t_start=t_start,
        t_end=t_end,
        message_keys=tuple(messages[key] for key in order),
        coverage=InterfaceCoverage(
            present=tuple(sorted(present)),
            absent=tuple(sorted(absent)),
            hidden_messages=sum(
                item.coverage.hidden_messages for item in children
            ),
        ),
        ciphered_count=_count_ciphered(ue, t_start, t_end),
        children=tuple(item.instance_id for item in children),
        closed_by=worst.closed_by,
        origin=InstanceOrigin.DETECTED,
    )


def _get_severity(instance: ProcedureInstance) -> int:
    return _SEVERITY.index(instance.outcome.partition("::")[0])


def _count_ciphered(ue: UEMessages, first: int, last: int) -> int:
    return sum(
        record.cipher_state is CipherState.CIPHERED
        for record in ue.history.list_between(first, last)
    )


def _explain_outcome(candidate: Candidate, interfaces: Collection[str]) -> str:
    """Name the absent interface, if it hides the end (table C7-9)."""
    if candidate.outcome == SUCCESS:
        return SUCCESS
    signature = candidate.signature
    if candidate.closed_by is ClosingReason.END:
        missing = [c for c in signature.required if c.ref not in candidate.refs]
    else:
        missing = list(signature.end.any)
    if missing and all(
        is_on_absent_interface(item, interfaces) for item in missing
    ):
        return f"incomplete::interface-missing:{missing[0].interface}"
    return candidate.outcome


def _list_wanted_conditions(
    signature: SimpleSignature, variant: SignedVariant | None
) -> list[MessageCondition]:
    """Return the conditions that a run of this variant should meet.

    A family lists the messages of all its variants. A message that only
    another variant asks for, or that this one must not have, is not missing.
    Without a variant, only the messages of every variant are wanted.
    """
    tests = () if variant is None else variant.when or ()
    wanted = _list_named_refs(tests)
    foreign = {
        ref
        for other in signature.variants or ()
        for ref in _list_named_refs(other.when or ())
    } - wanted
    foreign |= {test.absent for test in tests if isinstance(test.absent, str)}
    required = {condition.ref for condition in signature.required}
    conditions = {
        condition.ref: condition
        for condition in (*signature.expected, *signature.required)
        if condition.ref in required or condition.ref not in foreign
    }
    return list(conditions.values())


def _list_named_refs(tests: Iterable[VariantTest]) -> set[str]:
    """Return the messages that the tests ask for."""
    names: set[str] = set()
    for test in tests:
        names |= {
            name for name in (test.present, test.on) if isinstance(name, str)
        }
        names |= _list_named_refs(test.any or ())
    return names


def _compute_completeness(
    candidate: Candidate,
    conditions: Sequence[MessageCondition],
    ue: UEMessages,
) -> float:
    visible = [
        condition
        for condition in conditions
        if not is_on_absent_interface(condition, ue.context.interfaces.keys())
    ]
    if not visible:
        return 1.0
    ciphered = list_ciphered_refs(candidate, visible, ue.history)
    found = sum(
        1.0
        if condition.ref in candidate.refs
        # Something is in the place of the message, but nobody can read it.
        else 0.5 * (condition.ref in ciphered)
        for condition in visible
    )
    return found / len(visible)


def _compute_classification(best: float, second: float | None) -> float:
    """Lower the score of the variant when another one is almost as good.

    With the same score, half of it stays. From a distance of 0.5, the
    second variant is no doubt.
    """
    if second is None:
        return best
    return best * min(1.0, 0.5 + best - second)


def _weigh(
    completeness: float, ending: float, classification: float, linking: float
) -> InstanceConfidence:
    return InstanceConfidence(
        score=round(
            _COMPLETENESS_WEIGHT * completeness
            + _ENDING_WEIGHT * ending
            + _CLASSIFICATION_WEIGHT * classification
            + _LINKING_WEIGHT * linking,
            _DIGITS,
        ),
        completeness=round(completeness, _DIGITS),
        ending=ending,
        classification=round(classification, _DIGITS),
        linking=round(linking, _DIGITS),
    )


def _build_coverage(
    candidate: Candidate,
    conditions: Sequence[MessageCondition],
    interfaces: Collection[str],
) -> InterfaceCoverage:
    signature = candidate.signature
    named = {
        condition.interface
        for condition in (
            *signature.start.any,
            *signature.required,
            *signature.expected,
            *signature.end.any,
        )
        if condition.interface is not None
    }
    # The interfaces of the matched messages count too, because a condition
    # does not always name its interface.
    named |= {
        record.interface for _, record in candidate.messages if record.interface
    }
    return InterfaceCoverage(
        present=tuple(sorted(named.intersection(interfaces))),
        absent=tuple(sorted(named.difference(interfaces))),
        hidden_messages=sum(
            condition.count
            for condition in conditions
            if is_on_absent_interface(condition, interfaces)
        ),
    )
