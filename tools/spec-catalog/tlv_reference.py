"""Message definitions of pycrate, to compare with the tables of TLV IEs."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from importlib import import_module
from typing import Any, Final

from psim_core.model.errors import NotFoundError
from psim_core.model.spec_entry import SpecEntry, SpecIE
from psim_core.model.spec_generation import DifferenceKind, SpecDifference

type Code = tuple[int, int | None]

# The private extension. pycrate has it in each message.
_PRIVATE: Final = 255


@dataclass(frozen=True, slots=True)
class ReferenceIE:
    """One IE of pycrate, with the IEs inside it."""

    is_mandatory: bool
    children: Mapping[Code, ReferenceIE] = field(default_factory=dict)


def load_reference(name: str) -> Mapping[Code, ReferenceIE]:
    """Return the IEs of a message by their code.

    Raises:
        NotFoundError: pycrate has no such class.
    """
    module_name, message = name.split(".")
    module = import_module(f"pycrate_mobile.{module_name}")
    kind = getattr(module, message, None)
    if kind is None:
        raise NotFoundError(f"pycrate has no {name}")
    lists = [part for part in kind()._content if hasattr(part, "MAND")]
    return _read_list(module, type(lists[0]), ()) if lists else {}


def _read_list(
    module: Any, kind: Any, parents: tuple[Any, ...]
) -> dict[Code, ReferenceIE]:
    result: dict[Code, ReferenceIE] = {}
    if kind in parents:
        return result
    for is_mandatory, source in ((True, kind.MAND), (False, kind.OPT)):
        # Two classes of pycrate have a number where a tuple has to be.
        items = (source,) if isinstance(source, int) else source
        for item in items:
            if item == _PRIVATE:
                continue
            if isinstance(item, tuple):
                code, inner = item, source[item][0]
            else:
                code, inner = (item, None), module.PFCPIELUT.get(item)
            children: dict[Code, ReferenceIE] = {}
            if hasattr(inner, "MAND"):
                children = _read_list(module, inner, (*parents, kind))
            result[code] = ReferenceIE(is_mandatory, children)
    return result


def compare_message(
    entry: SpecEntry, reference: Mapping[Code, ReferenceIE]
) -> Iterator[SpecDifference]:
    """Return where the tables and pycrate differ.

    pycrate has one name for optional and conditional. The ID of an IE that
    only pycrate has is its code, because the names are different.
    """
    yield from _compare(entry.spec_key, "", entry.ies, reference)


def _compare(
    key: str,
    path: str,
    ies: tuple[SpecIE, ...],
    reference: Mapping[Code, ReferenceIE],
) -> Iterator[SpecDifference]:
    known = set()
    for ie in ies:
        code = _get_code(ie, reference)
        if code[0] == _PRIVATE:
            continue
        known.add(code)
        place = f"{path}/{ie.id}".removeprefix("/")
        other = reference.get(code)
        if other is None:
            yield SpecDifference(
                spec_key=key, ie=place, kind=DifferenceKind.ADDED
            )
            continue
        for kind, spec, value in (
            (
                DifferenceKind.PRESENCE,
                _describe_presence(is_mandatory=ie.presence == "M"),
                _describe_presence(is_mandatory=other.is_mandatory),
            ),
            (
                DifferenceKind.TYPE,
                _describe_content(ie.children),
                _describe_content(other.children),
            ),
        ):
            if spec != value:
                yield SpecDifference(
                    spec_key=key,
                    ie=place,
                    kind=kind,
                    spec=spec,
                    reference=value,
                )
        if ie.children and other.children:
            yield from _compare(key, place, ie.children, other.children)
    for number, instance in reference.keys() - known:
        name = f"type {number}"
        if instance is not None:
            name = f"{name} instance {instance}"
        place = f"{path}/{name}".removeprefix("/")
        yield SpecDifference(
            spec_key=key, ie=place, kind=DifferenceKind.REMOVED
        )


def _get_code(ie: SpecIE, reference: Mapping[Code, ReferenceIE]) -> Code:
    if ie.attrs is None or ie.attrs.ie_type is None:
        raise NotFoundError(f"{ie.id} has no code")
    has_instance = any(code[1] is not None for code in reference)
    instance = ie.attrs.instance
    if has_instance and instance is None:
        instance = 0  # The document has no number for some IEs.
    return ie.attrs.ie_type, instance


def _describe_presence(*, is_mandatory: bool) -> str:
    return "mandatory" if is_mandatory else "not mandatory"


def _describe_content(children: object) -> str:
    return "group" if children else "value"
