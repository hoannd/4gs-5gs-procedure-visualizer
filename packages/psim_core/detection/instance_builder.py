"""Procedure Instance of a closed candidate (SAD C.7.5 and C.7.7)."""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from typing import Final

from psim_core.detection.signature_matcher import SUCCESS, Candidate
from psim_core.detection.variant_scores import score_variants
from psim_core.model import MessageRecord, ProcedureInstance, UEContext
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


@dataclass(frozen=True, slots=True)
class UEMessages:
    """One UE, its messages in the order of time, and their links."""

    context: UEContext
    records: Sequence[MessageRecord]
    timeline: Mapping[str, TimelineEntry]


def build_instance(
    detection_rev: str, number: int, candidate: Candidate, ue: UEMessages
) -> ProcedureInstance:
    """Describe a candidate: its variant, its outcome and its confidence.

    Args:
        detection_rev: The run that the instance belongs to.
        number: The place of the instance in this run, from 1.
        candidate: The messages that met the conditions.
        ue: The UE of these messages.
    """
    interfaces = ue.context.interfaces.keys()
    (best, score), *others = score_variants(candidate, interfaces)
    t_start, t_end = candidate.start.ts, candidate.last.ts
    return ProcedureInstance(
        instance_id=f"pi-{detection_rev.removeprefix('dt-')}-{number}",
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
        ciphered_count=sum(
            t_start <= record.ts <= t_end
            and record.cipher_state is CipherState.CIPHERED
            for record in ue.records
        ),
        closed_by=candidate.closed_by,
        origin=InstanceOrigin.DETECTED,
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
    linking = strong / len(candidate.matches)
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
