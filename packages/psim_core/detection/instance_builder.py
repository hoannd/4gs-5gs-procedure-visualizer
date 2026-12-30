"""Procedure Instance of a closed candidate (SAD C.7.5 and C.7.7)."""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from typing import Final

from psim_core.detection.chain_finder import Chain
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
from psim_core.model.timeline import TimelineEntry
from psim_core.model.vocabulary import CipherState, InstanceOrigin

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
        outcome=candidate.outcome,
        confidence=_build_confidence(
            candidate,
            interfaces,
            # A second variant with almost the same score is a doubt.
            score - (others[0][1] / 2 if others else 0),
            ue.timeline,
        ),
        t_start=t_start,
        t_end=t_end,
        message_keys=tuple(
            MatchedMessage(message_key=record.key, ref=ref)
            for ref, record in candidate.matches
        ),
        coverage=_build_coverage(candidate, interfaces),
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
    classification = 0.5 if others else 1.0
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
        message_keys=tuple(
            messages[record.key]
            for record in ue.history.list_between(t_start, t_end)
            if record.key in messages
        ),
        coverage=InterfaceCoverage(
            present=tuple(sorted(present)), absent=tuple(sorted(absent))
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


def _build_confidence(
    candidate: Candidate,
    interfaces: Collection[str],
    classification: float,
    timeline: Mapping[str, TimelineEntry],
) -> InstanceConfidence:
    signature = candidate.signature
    visible = {
        condition.ref
        for condition in (*signature.required, *signature.expected)
        if condition.interface is None or condition.interface in interfaces
    }
    completeness = (
        len(visible & candidate.refs) / len(visible) if visible else 1.0
    )
    ending = 1.0 if candidate.outcome == SUCCESS else 0.0
    classification = max(classification, 0.0)
    strong = sum(
        timeline[record.key].strength is LinkStrength.STRONG
        for _, record in candidate.matches
    )
    return _weigh(
        completeness, ending, classification, strong / len(candidate.matches)
    )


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
    candidate: Candidate, interfaces: Collection[str]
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
        record.interface for _, record in candidate.matches if record.interface
    }
    return InterfaceCoverage(
        present=tuple(sorted(named.intersection(interfaces))),
        absent=tuple(sorted(named.difference(interfaces))),
    )
