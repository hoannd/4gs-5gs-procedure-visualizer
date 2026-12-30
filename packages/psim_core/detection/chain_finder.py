"""Search for the signatures of a chain of families (SAD C.7.4)."""

from bisect import bisect_left
from collections.abc import Sequence
from dataclasses import dataclass

from psim_core.detection.signature_matcher import Candidate
from psim_core.detection.ue_history import UEHistory, get_place
from psim_core.model.durations import parse_duration
from psim_core.model.signature import CompositeSignature, SignatureComponent


@dataclass(frozen=True, slots=True)
class Chain:
    """Runs of simple families that follow each other, in their order."""

    signature: CompositeSignature
    parts: tuple[Candidate, ...]


def find_chains(
    signatures: Sequence[CompositeSignature],
    candidates: Sequence[Candidate],
    history: UEHistory,
) -> list[Chain]:
    """Return the chains of one UE. A candidate is in one chain at most.

    When two chains want one candidate, the one that starts first gets it.
    With the same start, the one with more parts gets it.

    Args:
        signatures: Signatures that `SignatureSet` checked.
        candidates: What the simple signatures found.
        history: The messages of the UE, and its states.
    """
    families: dict[str, list[Candidate]] = {}
    for candidate in sorted(candidates, key=_get_start):
        families.setdefault(candidate.signature.family, []).append(candidate)
    chains = []
    for signature in signatures:
        for last in families.get(signature.sequence[-1].family, []):
            parts = _find_parts(signature.sequence, last, families, history)
            if parts is not None:
                chains.append(Chain(signature, parts))
    chains.sort(
        key=lambda chain: (
            _get_start(chain.parts[0]),
            -len(chain.parts),
            chain.signature.family,
            _get_start(chain.parts[-1]),
        )
    )
    used: set[int] = set()
    chosen = []
    for chain in chains:
        wanted = {id(part) for part in chain.parts}
        if used.isdisjoint(wanted):
            used |= wanted
            chosen.append(chain)
    return chosen


def _find_parts(
    sequence: Sequence[SignatureComponent],
    last: Candidate,
    families: dict[str, list[Candidate]],
    history: UEHistory,
) -> tuple[Candidate, ...] | None:
    """Return the runs that end with `last`, or None."""
    if not _fits(sequence[-1], last, history):
        return None
    parts = [last]
    for component, follower in zip(
        reversed(sequence[:-1]), reversed(sequence[1:]), strict=True
    ):
        # Only the nearest run counts. An older one belongs to an earlier
        # moment, and something else happened to the UE since then.
        runs = families.get(component.family, [])
        number = bisect_left(runs, _get_start(parts[-1]), key=_get_start)
        if number == 0:
            return None
        nearest = runs[number - 1]
        if not _fits(component, nearest, history):
            return None
        gap = parts[-1].start.ts - nearest.last.ts
        if gap > parse_duration(follower.within or "0s"):
            return None
        parts.append(nearest)
    return tuple(reversed(parts))


def _fits(
    component: SignatureComponent, candidate: Candidate, history: UEHistory
) -> bool:
    ref, start = candidate.matches[0]
    return (
        component.start_ref in {None, ref}
        and start.meets(component.where or {})
        and (
            component.ue_state is None
            or history.test_state(component.ue_state, get_place(start))
            is not False
        )
    )


def _get_start(candidate: Candidate) -> tuple[int, int, int]:
    return get_place(candidate.start)
