"""Signatures that S6 reads, with their revision (SAD C.7.1)."""

from collections.abc import Collection, Iterator, Mapping
from dataclasses import dataclass
from typing import Final

from psim_core.detection.ue_history import OPPOSITES
from psim_core.model.errors import InputDataError
from psim_core.model.signature import (
    CompositeSignature,
    MessageCondition,
    PriorMessage,
    SimpleSignature,
    VariantTest,
)

_LATER: Final = "arrives with R1-11b"


@dataclass(frozen=True, slots=True)
class SignatureSet:
    """All signature files of `content/signatures/`."""

    signature_rev: str
    signatures: tuple[SimpleSignature | CompositeSignature, ...]

    def check(self) -> None:
        """Check that S6 can obey each signature.

        A part that S6 leaves out without a word would give a wrong variant.
        So an unknown part stops the stage.

        Raises:
            InputDataError: There is no signature, or one has a part that
                this version does not have.
        """
        if not self.signatures:
            raise InputDataError("the content has no signature")
        families = {item.family: item for item in self.list_simple()}
        for signature in self.signatures:
            problems = (
                _list_problems(signature)
                if isinstance(signature, SimpleSignature)
                else _list_chain_problems(signature, families)
            )
            for problem in problems:
                raise InputDataError(f"signature {signature.family}: {problem}")

    def list_simple(self) -> tuple[SimpleSignature, ...]:
        """Return the signatures of one family each."""
        return tuple(
            item
            for item in self.signatures
            if isinstance(item, SimpleSignature)
        )

    def list_composite(self) -> tuple[CompositeSignature, ...]:
        """Return the signatures of a chain of families."""
        return tuple(
            item
            for item in self.signatures
            if isinstance(item, CompositeSignature)
        )


def list_conditions(signature: SimpleSignature) -> list[MessageCondition]:
    """Return the conditions of a signature that messages can meet."""
    return [
        *signature.start.any,
        *signature.required,
        *signature.expected,
        *signature.end.any,
    ]


def needs_state(signature: SimpleSignature) -> bool:
    """Tell whether a condition asks for the state of the UE."""
    return any(
        condition.ue_state is not None
        for condition in (*list_conditions(signature), *signature.exclude)
    )


def _list_problems(signature: SimpleSignature) -> Iterator[str]:
    if signature.variants is None:
        yield "it needs variants"
    states = set(signature.ue_state_after or ())
    if any(OPPOSITES[state] in states for state in states):
        yield "ue_state_after has two states that exclude each other"
    names = {condition.ref for condition in list_conditions(signature)}
    yield from _list_condition_problems(signature, names)
    yield from _list_window_problems(signature)
    for variant in signature.variants or ():
        for test in variant.when or ():
            yield from _list_test_problems(test, names)


def _list_condition_problems(
    signature: SimpleSignature, names: Collection[str | None]
) -> Iterator[str]:
    for condition in list_conditions(signature):
        if condition.ref is None:
            yield f"{condition.msg_type} needs a ref"
        if condition.after is not None and condition.after not in names:
            yield f"no condition has the ref {condition.after}"
    for condition in (
        *signature.start.any,
        *signature.required,
        *signature.expected,
        *signature.exclude,
    ):
        if condition.fallback or condition.last:
            yield f"{condition.msg_type}: only an end has fallback or last"
    for condition in signature.exclude:
        if condition.after is not None or condition.count > 1:
            yield f"{condition.msg_type}: exclude has no after and no count"


def _list_window_problems(signature: SimpleSignature) -> Iterator[str]:
    # Without a window, the first message must also be the last one (Z.2.9).
    if signature.window is not None:
        return
    ends = {
        end.ref
        for end in signature.end.any
        if not (end.fallback or end.last or end.after) and end.count == 1
    }
    if not {start.ref for start in signature.start.any} <= ends:
        yield "it needs a window, because its start is not its end"


def _list_test_problems(
    test: VariantTest, names: Collection[str | None]
) -> Iterator[str]:
    for reference in (test.present, test.absent, test.on):
        if isinstance(reference, PriorMessage):
            yield f"a test of an earlier message {_LATER}"
        elif reference is not None and reference not in names:
            yield f"no condition has the ref {reference}"
    for part in test.any or ():
        yield from _list_test_problems(part, names)


def _list_chain_problems(
    signature: CompositeSignature, families: Mapping[str, SimpleSignature]
) -> Iterator[str]:
    if signature.window or signature.expected or signature.exclude:
        yield "a chain has no window, no expected and no exclude"
    if any(variant.when is not None for variant in signature.variants):
        yield "a variant of a chain has no when"
    first, *others = signature.sequence
    if first.within is not None:
        yield f"nothing comes before {first.ref}, so it has no within"
    for component in others:
        if component.within is None:
            yield f"{component.ref} needs a within"
    refs = [component.ref for component in signature.sequence]
    if len(set(refs)) < len(refs):
        yield "two parts have the same ref"
    for component in signature.sequence:
        family = families.get(component.family)
        if family is None:
            yield f"no simple signature has the family {component.family}"
        elif component.start_ref is not None and component.start_ref not in {
            start.ref for start in family.start.any
        }:
            yield f"{component.family} has no start {component.start_ref}"
