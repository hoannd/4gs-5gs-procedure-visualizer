"""Choice of the variant of an instance (SAD C.7.3)."""

from collections.abc import Collection

from psim_core.detection.signature_matcher import Candidate
from psim_core.detection.signature_set import list_conditions
from psim_core.detection.ue_history import UEHistory, get_place
from psim_core.model.signature import SignedVariant, VariantTest


def score_variants(
    candidate: Candidate, interfaces: Collection[str], history: UEHistory
) -> list[tuple[SignedVariant, float]]:
    """Return the variants of the family, the best one first.

    Args:
        candidate: The messages of the instance.
        interfaces: Interfaces on which the trace has messages of the UE.
        history: The states of the UE.

    Two variants with one score stay in the order of the file.
    """
    hidden = {
        condition.ref
        for condition in list_conditions(candidate.signature)
        if condition.interface is not None
        and condition.interface not in interfaces
    }
    scores = [
        (variant, _score(variant, candidate, hidden, history))
        for variant in candidate.signature.variants or ()
    ]
    return sorted(scores, key=lambda item: -item[1])


def _score(
    variant: SignedVariant,
    candidate: Candidate,
    hidden: Collection[str | None],
    history: UEHistory,
) -> float:
    if variant.when is None:
        return 1.0
    total = met = 0
    for test in variant.when:
        answer = _evaluate(test, candidate, hidden, history)
        if answer is None:
            continue
        total += test.weight
        met += test.weight if answer else 0
    return met / total if total else 0.0


def _evaluate(
    test: VariantTest,
    candidate: Candidate,
    hidden: Collection[str | None],
    history: UEHistory,
) -> bool | None:
    """Return None when the trace cannot answer the question."""
    if test.any is not None:
        answers = [
            _evaluate(part, candidate, hidden, history) for part in test.any
        ]
        if True in answers:
            return True
        return None if None in answers else False
    if test.ue_state is not None:
        return history.test_state(test.ue_state, get_place(candidate.start))
    present = test.present is not None
    reference = test.present if present else test.absent or test.on
    if reference in hidden:
        return None
    if test.on is not None:
        where = test.where or {}
        return any(
            record.meets(where)
            for ref, record in candidate.matches
            if ref == test.on
        )
    return (reference in candidate.refs) == present
