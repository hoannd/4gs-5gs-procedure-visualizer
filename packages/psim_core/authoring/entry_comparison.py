"""Compare the IEs of two forms of one Spec Entry."""

from collections.abc import Iterator, Sequence

from psim_core.model.spec_entry import SpecIE
from psim_core.model.spec_generation import DifferenceKind, SpecDifference


def compare_ies(
    spec_key: str,
    ies: Sequence[SpecIE],
    reference: Sequence[SpecIE],
    path: str = "",
) -> Iterator[SpecDifference]:
    """Return the IEs that differ in presence, type or attributes.

    The parts of an IE that only one side has are not in the list.
    """
    left = {ie.id: ie for ie in ies}
    right = {ie.id: ie for ie in reference}
    for name in left | right:
        place = f"{path}/{name}".removeprefix("/")
        if name not in right or name not in left:
            kind = (
                DifferenceKind.ADDED if name in left else DifferenceKind.REMOVED
            )
            yield SpecDifference(spec_key=spec_key, ie=place, kind=kind)
            continue
        one, two = left[name], right[name]
        for kind, new, old in (
            (DifferenceKind.PRESENCE, one.presence, two.presence),
            (DifferenceKind.TYPE, one.type, two.type),
            (DifferenceKind.CODE, _describe_code(one), _describe_code(two)),
        ):
            if new != old:
                yield SpecDifference(
                    spec_key=spec_key,
                    ie=place,
                    kind=kind,
                    spec=new,
                    reference=old,
                )
        yield from compare_ies(spec_key, one.children, two.children, place)


def _describe_code(ie: SpecIE) -> str | None:
    """Return the attributes, which have the codes of the protocol."""
    if ie.attrs is None:
        return None
    values = ie.attrs.model_dump(mode="json", exclude_none=True)
    return ", ".join(f"{name}={values[name]}" for name in sorted(values))
