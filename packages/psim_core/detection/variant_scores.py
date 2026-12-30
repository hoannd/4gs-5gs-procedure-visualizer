"""Choice of the variant of an instance (SAD C.7.3)."""

from collections.abc import Collection, Mapping

from psim_core.detection.hidden_messages import list_hidden_refs
from psim_core.detection.signature_matcher import Candidate
from psim_core.detection.ue_history import UEHistory, get_place
from psim_core.model.signature import (
    PriorMessage,
    SignedVariant,
    VariantTest,
)


def score_variants(
    candidate: Candidate, interfaces: Collection[str], history: UEHistory
) -> list[tuple[SignedVariant, float]]:
    """Return the variants of the family, the best one first.

    Args:
        candidate: The messages of the instance.
        interfaces: Interfaces on which the trace has messages of the UE.
        history: The messages and the states of the UE.

    Two variants with one score stay in the order of the file.
    """
    judge = _Judge(candidate, interfaces, history)
    scores = [
        (variant, judge.score(variant))
        for variant in candidate.signature.variants or ()
    ]
    return sorted(scores, key=lambda item: -item[1])


class _Judge:
    """Answer the tests of the variants for one candidate."""

    def __init__(
        self,
        candidate: Candidate,
        interfaces: Collection[str],
        history: UEHistory,
    ) -> None:
        self._candidate = candidate
        self._interfaces = interfaces
        self._history = history
        self._place = get_place(candidate.start)
        self._hidden = list_hidden_refs(candidate, interfaces, history)

    def score(self, variant: SignedVariant) -> float:
        if variant.when is None:
            return 1.0
        total = met = 0
        for test in variant.when:
            answer = self._evaluate(test)
            if answer is None:
                continue
            total += test.weight
            met += test.weight if answer else 0
        return met / total if total else 0.0

    def _evaluate(self, test: VariantTest) -> bool | None:
        """Return None when the trace cannot answer the question."""
        if test.any is not None:
            answers = [self._evaluate(part) for part in test.any]
            if True in answers:
                return True
            return None if None in answers else False
        if test.ue_state is not None:
            return self._history.test_state(test.ue_state, self._place)
        if test.absent is not None:
            answer = self._has(test.absent)
            return None if answer is None else not answer
        if test.on is not None:
            return self._has_value(test.on, test.where or {})
        return self._has(test.present)

    def _has_value(self, name: str, where: Mapping[str, str]) -> bool | None:
        if name in self._hidden:
            return None
        return any(
            record.meets(where)
            for ref, record in self._candidate.messages
            if ref == name
        )

    def _has(self, target: str | PriorMessage | None) -> bool | None:
        if isinstance(target, PriorMessage):
            if target.interface not in {None, *self._interfaces}:
                return None
            return self._history.test_prior(target, self._place)
        if target in self._hidden:
            return None
        return target in self._candidate.refs
