"""Find the mandatory IEs of a message that no node of its tree shows."""

from collections.abc import Iterator, Sequence
from typing import Final

from psim_core.model.message_detail import DetailNode
from psim_core.model.spec_entry import SpecIE

# These four bits have no meaning. Wireshark does not show them in each
# message, such as after the type of a 5GS deregistration by the network.
_SPARE_TYPE: Final = "Spare half octet"


def list_missing_ies(
    nodes: Sequence[DetailNode], ies: Sequence[SpecIE], path: str = ""
) -> Iterator[str]:
    """Return the path of each mandatory IE whose parent is in the tree.

    Spare bits do not count.
    """
    found = list(_find_ies(nodes))
    ids = {node.spec_ie for node in found}
    expected = {ie.id: ie for ie in _list_expected(ies, ids)}
    for ie in expected.values():
        is_needed = ie.presence == "M" and ie.type != _SPARE_TYPE
        if is_needed and ie.id not in ids:
            yield f"{path}{ie.id}"
    for node in found:
        children = expected[node.spec_ie or ""].children
        yield from list_missing_ies(
            node.children or (), children, f"{path}{node.spec_ie}/"
        )


def _find_ies(nodes: Sequence[DetailNode]) -> Iterator[DetailNode]:
    """Return the nodes of one level of the entry."""
    for node in nodes:
        if node.spec_ie is not None:
            yield node
        else:
            yield from _find_ies(node.children or ())


def _list_expected(ies: Sequence[SpecIE], ids: set[str | None]) -> list[SpecIE]:
    """Leave out the IEs of the header, and the forms that a body lacks."""
    expected = []
    forms = []
    for ie in ies:
        if _has_attribute(ie, "branch"):
            forms.append(_list_expected(ie.children, ids))
        elif not _has_attribute(ie, "in"):
            expected.append(ie)
    counts = [sum(ie.id in ids for ie in form) for form in forms]
    if any(counts):
        expected += forms[counts.index(max(counts))]
    return expected


def _has_attribute(ie: SpecIE, name: str) -> bool:
    return bool(getattr(ie.attrs, name, None))
