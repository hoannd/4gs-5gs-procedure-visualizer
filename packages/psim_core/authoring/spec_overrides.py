"""Put the additions of a person on a generated Spec Entry (D.5.6)."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass

from psim_core.authoring.source_document import Location
from psim_core.model.identifiers import compute_json_rev
from psim_core.model.spec_entry import SpecEntry, SpecIE
from psim_core.model.spec_override import IEOverride, SpecOverride


@dataclass(frozen=True, slots=True)
class OverrideFault:
    """A part of an override that does not fit the generated entry."""

    location: Location
    message: str


def compute_entry_hash(entry: SpecEntry) -> str:
    """Return the hash of the part that a person compares with the spec."""
    fields = entry.model_dump(mode="json", exclude={"generated"})
    return compute_json_rev(fields)


def apply_override(
    entry: SpecEntry, override: SpecOverride
) -> tuple[SpecEntry, list[OverrideFault]]:
    """Return the complete entry, and the parts that do not fit.

    A part that does not fit is not in the entry. The entry is reviewed only
    if it is still the one that the person saw.
    """
    ies = entry.ies
    faults: list[OverrideFault] = []
    for location, path, changes in _iterate_changes(override):
        found = list(_find_ies(ies, path))
        fault = _find_fault(path, found, changes)
        if fault is None:
            ies = _change_ie(ies, path, changes)
        else:
            faults.append(OverrideFault(location, fault))
    fields = {"name": override.name, "direction": override.direction}
    changed = {key: value for key, value in fields.items() if value is not None}
    result = entry.model_copy(update={**changed, "ies": ies})
    review = override.review
    if review is None or review.entry_hash != compute_entry_hash(result):
        return result, faults
    generated = result.generated.model_copy(update={"reviewed": True})
    return result.model_copy(update={"generated": generated}), faults


def _iterate_changes(
    override: SpecOverride,
) -> Iterator[tuple[Location, str, Mapping[str, object]]]:
    """Return the place in the file, the path and the new fields of each IE."""
    for index, item in enumerate(override.ies):
        yield ("ies", index), item.ie, _list_additions(item)
    for index, group in enumerate(override.exceptions):
        changes = {"presence": group.presence, "condition": group.condition}
        for number, path in enumerate(group.ies):
            yield ("exceptions", index, "ies", number), path, changes


def _list_additions(item: IEOverride) -> dict[str, object]:
    names = item.model_fields_set - {"ie"}
    return {name: getattr(item, name) for name in names}


def _find_ies(ies: tuple[SpecIE, ...], path: str) -> Iterator[SpecIE]:
    """Return the IEs with this path. An ID can have a `/` in it."""
    for ie in ies:
        if ie.id == path:
            yield ie
        elif path.startswith(f"{ie.id}/"):
            yield from _find_ies(ie.children, path.removeprefix(f"{ie.id}/"))


def _find_fault(
    path: str, found: list[SpecIE], changes: Mapping[str, object]
) -> str | None:
    if len(found) != 1:
        count = "no" if not found else str(len(found))
        return f"the generated entry has {count} IE {path}"
    if "children" in changes and found[0].children:
        return f"the generated entry has the parts of {path} already"
    if changes.get("presence") == found[0].presence:
        return f"the generated entry has this presence of {path} already"
    return None


def _change_ie(
    ies: tuple[SpecIE, ...], path: str, changes: Mapping[str, object]
) -> tuple[SpecIE, ...]:
    result = []
    for ie in ies:
        update = changes if ie.id == path else {}
        if path.startswith(f"{ie.id}/"):
            rest = path.removeprefix(f"{ie.id}/")
            update = {"children": _change_ie(ie.children, rest, changes)}
        result.append(ie.model_copy(update=update) if update else ie)
    return tuple(result)
