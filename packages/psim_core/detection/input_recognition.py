"""Kind of the input: one capture for each case, or a long trace (SAD C.2.4)."""

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import groupby

from psim_core.model import ProcedureInstance, UEContext
from psim_core.model.vocabulary import InputKind


@dataclass(frozen=True, slots=True)
class RecognizedInput:
    """What the Studio starts with. A person can choose the other kind."""

    kind: InputKind
    # The variant that the trace shows. None for a long trace, and when no
    # signature found a procedure.
    variant_key: str | None = None


def recognize_input(
    contexts: Sequence[UEContext], instances: Sequence[ProcedureInstance]
) -> RecognizedInput:
    """Tell whether the trace shows one case of one UE.

    A UE must often attach or become idle before the case can start. So the
    trace can have other cases before its own one, which is the last one. A
    trace that comes back to a case that it left is a long trace.

    Args:
        contexts: The UEs of the correlation. Each one has messages.
        instances: All instances of one detection on this correlation.
    """
    if len(contexts) != 1:
        return RecognizedInput(InputKind.LONG_TRACE)
    # A chain stands for its parts.
    whole = sorted(
        (item for item in instances if item.parent is None),
        key=lambda item: (item.t_start, item.t_end),
    )
    cases = [case for case, _ in groupby(whole, key=_get_case)]
    if len(set(cases)) < len(cases):
        return RecognizedInput(InputKind.LONG_TRACE)
    return RecognizedInput(
        InputKind.ONE_CASE, whole[-1].variant_key if whole else None
    )


def _get_case(instance: ProcedureInstance) -> str:
    # The last letter of the key names the variant in its case.
    return instance.variant_key[:-1]
