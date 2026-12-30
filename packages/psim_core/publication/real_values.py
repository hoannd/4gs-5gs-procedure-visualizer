"""Real values that must not be in a pack, and where they come from."""

import re
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from typing import Final

from psim_core.model.catalog import UEIdentifier
from psim_core.model.privacy_rules import (
    IdentifierKinds,
    PrivacyRules,
    TextDigits,
    ValueKind,
)

_NUMBERS: Final = frozenset(
    {ValueKind.SUBSCRIBER, ValueKind.PHONE_NUMBER, ValueKind.DEVICE}
)
_DIGITS: Final = re.compile(r"[0-9]+")


@dataclass(frozen=True, slots=True)
class RealValue:
    """A value in the common form of its kind.

    A number is decimal, and a key is a row of hexadecimal digits. The text
    is not in `repr`, so a log cannot get it by accident.
    """

    kind: ValueKind
    text: str = field(repr=False)
    # The length of the ID of a cell or a station.
    bits: int | None = None


def list_ue_values(
    identifiers: Iterable[UEIdentifier], rules: PrivacyRules
) -> Iterator[RealValue]:
    """Return the values that the identifiers of a UE Context name.

    An identifier such as an SUPI has its number inside a longer text. The
    forms of the catalogue find it there.
    """
    kinds = _map_kinds(rules.identifiers)
    forms = [(re.compile(form.pattern), form) for form in rules.texts]
    for item in identifiers:
        if item.kind not in kinds:
            continue
        found = False
        for pattern, form in forms:
            for match in pattern.finditer(item.value):
                found = True
                groups = match.groupdict()
                text = groups["value"]
                if (
                    form.kind is ValueKind.CELL
                    or form.digits is TextDigits.HEXADECIMAL
                ):
                    text = str(int(text, 16))
                elif "country" in groups:
                    text = groups["country"] + groups["network"] + text
                yield RealValue(form.kind, text, form.bits)
        if not found:
            for kind in kinds[item.kind]:
                yield RealValue(kind, _cut_words(kind, item.value))


def _cut_words(kind: ValueKind, text: str) -> str:
    """Return the number without the words around it.

    The scan must also work when the catalogue lost the form of the text.
    """
    if kind not in _NUMBERS:
        return text
    return max(_DIGITS.findall(text), key=len, default=text)


def _map_kinds(rules: IdentifierKinds) -> Mapping[str, tuple[ValueKind, ...]]:
    kinds = {
        name: (kind,) for kind, names in rules.masked.items() for name in names
    }
    # The context does not keep the role, so the value can have each kind.
    return kinds | {
        name: tuple(roles.values()) for name, roles in rules.by_role.items()
    }
