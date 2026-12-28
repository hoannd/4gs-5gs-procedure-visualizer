"""Signatures that S6 reads, with their revision (SAD C.7.1)."""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Final

from psim_core.model.errors import InputDataError
from psim_core.model.signature import (
    CompositeSignature,
    MessageCondition,
    PriorMessage,
    SimpleSignature,
    VariantTest,
)

_LATER: Final = "arrives with R1"


@dataclass(frozen=True, slots=True)
class SignatureSet:
    """All signature files of `content/signatures/`."""

    signature_rev: str
    signatures: tuple[SimpleSignature | CompositeSignature, ...]

    def list_simple(self) -> tuple[SimpleSignature, ...]:
        """Return the signatures, after a check that S6 can obey each one.

        A part that S6 leaves out without a word would give a wrong variant.
        So an unknown part stops the stage.

        Raises:
            InputDataError: There is no signature, or one has a part that
                this version does not have.
        """
        if not self.signatures:
            raise InputDataError("the content has no signature")
        simple = []
        for signature in self.signatures:
            if isinstance(signature, CompositeSignature):
                raise InputDataError(
                    f"signature {signature.family}: a chain of families "
                    f"{_LATER}"
                )
            for problem in _list_problems(signature):
                raise InputDataError(f"signature {signature.family}: {problem}")
            simple.append(signature)
        return tuple(simple)


def list_conditions(signature: SimpleSignature) -> list[MessageCondition]:
    """Return the conditions of a signature that messages can meet."""
    return [
        *signature.start.any,
        *signature.required,
        *signature.expected,
        *signature.end.any,
    ]


def _list_problems(signature: SimpleSignature) -> Iterator[str]:
    if signature.window is None:
        yield f"a signature without a window {_LATER}"
    if signature.variants is None:
        yield f"a signature without variants {_LATER}"
    conditions = list_conditions(signature)
    for condition in conditions:
        if condition.ref is None:
            yield f"{condition.msg_type} needs a ref"
    names = {condition.ref for condition in conditions}
    for condition in (*conditions, *signature.exclude):
        yield from _list_condition_problems(condition)
        if condition.after is not None and condition.after not in names:
            yield f"no condition has the ref {condition.after}"
    for variant in signature.variants or ():
        for test in variant.when or ():
            yield from _list_test_problems(test, names)


def _list_condition_problems(condition: MessageCondition) -> Iterator[str]:
    parts = {
        "count": condition.count > 1,
        "ue_state": condition.ue_state is not None,
        "without_prior": condition.without_prior is not None,
        "without_next": condition.without_next is not None,
        "fallback": condition.fallback,
        "last": condition.last,
    }
    for name, is_used in parts.items():
        if is_used:
            yield f"{name} of {condition.msg_type} {_LATER}"


def _list_test_problems(
    test: VariantTest, names: set[str | None]
) -> Iterator[str]:
    if test.ue_state is not None:
        yield f"a test of ue_state {_LATER}"
    for reference in (test.present, test.absent, test.on):
        if isinstance(reference, PriorMessage):
            yield f"a test of an earlier message {_LATER}"
        elif reference is not None and reference not in names:
            yield f"no condition has the ref {reference}"
    for part in test.any or ():
        yield from _list_test_problems(part, names)
