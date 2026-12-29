"""What each generator gives, and the comparison with a second source."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import Self

from psim_core.model.spec_entry import SpecEntry, SpecIE
from psim_core.model.spec_generation import DifferenceKind, SpecDifference


@dataclass(frozen=True, slots=True)
class Generation:
    """Entries, and where they differ from the second source."""

    entries: tuple[SpecEntry, ...]
    differences: tuple[SpecDifference, ...] = ()

    @classmethod
    def join(cls, parts: Iterable[Self]) -> Self:
        """Return the entries and the differences of all parts."""
        items = list(parts)
        return cls(
            tuple(entry for item in items for entry in item.entries),
            tuple(item for part in items for item in part.differences),
        )


def compare_entries(
    entry: SpecEntry, reference: tuple[SpecIE, ...] | None
) -> list[SpecDifference]:
    """Return the differences between an entry and the second source.

    `reference` is None if the second source does not have the message. The
    parts of an IE that only one side has are not in the list.
    """
    if reference is None:
        kind = DifferenceKind.ADDED
        return [SpecDifference(spec_key=entry.spec_key, ie="", kind=kind)]
    return list(_compare(entry.spec_key, "", entry.ies, reference))


def _compare(
    key: str, path: str, new: tuple[SpecIE, ...], old: tuple[SpecIE, ...]
) -> Iterator[SpecDifference]:
    left = {ie.id: ie for ie in new}
    right = {ie.id: ie for ie in old}
    for name in left | right:
        place = f"{path}/{name}".removeprefix("/")
        if name not in right or name not in left:
            kind = (
                DifferenceKind.ADDED if name in left else DifferenceKind.REMOVED
            )
            yield SpecDifference(spec_key=key, ie=place, kind=kind)
            continue
        one, two = left[name], right[name]
        for kind, spec, reference in (
            (DifferenceKind.PRESENCE, one.presence, two.presence),
            (DifferenceKind.TYPE, one.type, two.type),
            (DifferenceKind.CODE, _describe_code(one), _describe_code(two)),
        ):
            if spec != reference:
                yield SpecDifference(
                    spec_key=key,
                    ie=place,
                    kind=kind,
                    spec=spec,
                    reference=reference,
                )
        yield from _compare(key, place, one.children, two.children)


def _describe_code(ie: SpecIE) -> str | None:
    """Return the attributes, which have the codes of the protocol."""
    if ie.attrs is None:
        return None
    values = ie.attrs.model_dump(mode="json", exclude_none=True)
    return ", ".join(f"{name}={values[name]}" for name in sorted(values))
