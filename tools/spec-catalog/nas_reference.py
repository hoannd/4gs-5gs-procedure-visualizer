"""Message definitions of pycrate, to compare with the NAS tables.

pycrate gives no clause and no difference between optional and conditional
(SAD-PSIM-001, table D5-2). Thus the comparison has the IEI and the format of
each IE with an IEI, and the formats of the mandatory IEs in their order.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from importlib import import_module
from typing import Any, Final

from pycrate_mobile import TS24007

from psim_core.model.errors import NotFoundError
from psim_core.model.spec_entry import SpecEntry, SpecIE
from psim_core.model.spec_generation import DifferenceKind, SpecDifference

_FORMATS: Final[dict[type, str]] = {
    TS24007.Type1V: "V",
    TS24007.Type1TV: "TV",
    TS24007.Type2: "T",
    TS24007.Type3V: "V",
    TS24007.Type3TV: "TV",
    TS24007.Type4LV: "LV",
    TS24007.Type4TLV: "TLV",
    TS24007.Type6LVE: "LV-E",
    TS24007.Type6TLVE: "TLV-E",
}
_BITS_OF_OCTET: Final = 8
_HALF_OCTET: Final = "1/2"
_MESSAGE_TYPE: Final = "Message type"


@dataclass(frozen=True, slots=True)
class ReferenceIE:
    """One IE of pycrate. A mandatory IE has no IEI."""

    iei: str | None
    format: str
    length: str | None

    def __str__(self) -> str:
        """Return the format, and the length if the format has only one."""
        return " ".join(item for item in (self.format, self.length) if item)


def load_reference(name: str) -> tuple[ReferenceIE, ...]:
    """Return the IEs after the header of a message.

    Raises:
        NotFoundError: pycrate has no such class.
    """
    module, message = name.split(".")
    kind = getattr(import_module(f"pycrate_mobile.{module}"), message, None)
    if kind is None:
        raise NotFoundError(f"pycrate has no {name}")
    _, *parts = kind()._content
    return tuple(_read_part(part) for part in parts)


def _read_part(part: Any) -> ReferenceIE:
    kind = type(part)
    form = _FORMATS.get(kind)
    if form is None:
        return ReferenceIE(None, "V", _describe_length(part._bl))
    if kind is TS24007.Type1V:
        return ReferenceIE(None, form, _HALF_OCTET)
    if kind is TS24007.Type1TV:
        return ReferenceIE(f"{part._content[0].get_val():X}-", form, "1")
    has_tag = form.startswith("T")
    iei = f"{part._content[0].get_val():02X}" if has_tag else None
    if kind is TS24007.Type2:
        return ReferenceIE(iei, form, "1")
    length = None
    if kind in {TS24007.Type3V, TS24007.Type3TV}:
        bits = part._content[-1]._bl
        # Some IEs of a fixed length have no length in pycrate.
        if bits is not None:
            length = _describe_length(bits + _BITS_OF_OCTET * has_tag)
    return ReferenceIE(iei, form, length)


def _describe_length(bits: int) -> str:
    octets, rest = divmod(bits, _BITS_OF_OCTET)
    if rest == 0:
        return str(octets)
    return _HALF_OCTET if bits == _BITS_OF_OCTET // 2 else f"{bits} bits"


def compare_message(
    entry: SpecEntry, reference: tuple[ReferenceIE, ...]
) -> Iterator[SpecDifference]:
    """Return where the table and pycrate differ.

    The ID of an IE that only pycrate has is its IEI, because the names of
    pycrate are not those of the spec.
    """
    tagged = {iei: ie for ie in entry.ies if (iei := _get_iei(ie))}
    known = {ie.iei: ie for ie in reference if ie.iei}
    for iei, ie in tagged.items():
        spec = _convert(ie)
        other = known.get(iei)
        if other is None:
            yield SpecDifference(
                spec_key=entry.spec_key, ie=ie.id, kind=DifferenceKind.ADDED
            )
        elif not _is_same(spec, other):
            yield SpecDifference(
                spec_key=entry.spec_key,
                ie=ie.id,
                kind=DifferenceKind.CODE,
                spec=str(spec),
                reference=str(other),
            )
    for iei in known.keys() - tagged.keys():
        yield SpecDifference(
            spec_key=entry.spec_key,
            ie=f"IEI {iei}",
            kind=DifferenceKind.REMOVED,
        )
    left = [_convert(ie) for ie in _list_mandatory(entry)]
    right = [ie for ie in reference if ie.iei is None]
    if len(left) != len(right) or not all(
        map(_is_same, left, right, strict=True)
    ):
        yield SpecDifference(
            spec_key=entry.spec_key,
            ie="",
            kind=DifferenceKind.TYPE,
            spec=", ".join(map(str, left)),
            reference=", ".join(map(str, right)),
        )


def _get_iei(ie: SpecIE) -> str | None:
    return ie.attrs.iei if ie.attrs is not None else None


def _convert(ie: SpecIE) -> ReferenceIE:
    attrs = ie.attrs
    if attrs is None or attrs.format is None:
        raise NotFoundError(f"{ie.id} has no format")
    # pycrate has the length of a fixed format only.
    is_fixed = "L" not in attrs.format
    return ReferenceIE(
        attrs.iei, attrs.format, attrs.length if is_fixed else None
    )


def _is_same(spec: ReferenceIE, other: ReferenceIE) -> bool:
    if (spec.iei, spec.format) != (other.iei, other.format):
        return False
    return None in {spec.length, other.length} or spec.length == other.length


def _list_mandatory(entry: SpecEntry) -> list[SpecIE]:
    """Return the mandatory IEs after the message type.

    The IEs up to the message type are the header, which pycrate has in one
    part for all messages. The short service request has no message type, and
    its header has two IEs.
    """
    names = [ie.type for ie in entry.ies]
    start = names.index(_MESSAGE_TYPE) + 1 if _MESSAGE_TYPE in names else 2
    return [ie for ie in entry.ies[start:] if ie.presence == "M"]
