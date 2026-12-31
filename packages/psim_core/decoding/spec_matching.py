"""Find the node of each IE of a Spec Entry in the tree of a message (D.5.7).

The search uses the codes, the order and the paths that the message itself
has. A name of the dissector counts only for the parts of an ASN.1 type,
because the message has no code for them.
"""

import json
import re
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Final

from psim_core.model.message_detail import (
    DetailNode,
    MessageDetail,
    NodeKind,
)
from psim_core.model.spec_entry import SpecEntry, SpecIE
from psim_core.model.spec_match_rules import (
    CodeMatching,
    CodePart,
    JSONMatching,
    OctetMatching,
    SpecMatchRules,
)

_LENGTH_OCTETS: Final = {"LV": 1, "LV-E": 2, "TLV": 2, "TLV-E": 3}
_HALF_OCTET: Final = "1/2"
# The dissector shows the bits of a field, such as `.... .001 = `.
_BITS: Final = re.compile(r"[01.]{4} [01.]{4}(?= = )")
_MAP_TYPE: Final = "map("

type _Matches = dict[int, str]


def match_spec_ies(
    detail: MessageDetail, entry: SpecEntry | None, rules: SpecMatchRules
) -> MessageDetail:
    """Return the message with the ID of its IE in each node that is one.

    The ID is that of the level where the IE is, so the path in the entry is
    the IDs of the nodes around it. Without an entry, or without a rule for
    its protocol, no node has an ID. The result is the same object when each
    node has the right ID already.
    """
    rule = rules.protocols.get(entry.protocol) if entry else None
    matches: _Matches = {}
    if entry is not None and rule is not None:
        reader = _ByteReader({item.id: item.data for item in detail.sources})
        match rule:
            case CodeMatching():
                _CodeMatcher(rule, reader, matches).match(
                    detail.tree, entry.ies
                )
            case OctetMatching():
                _OctetMatcher(rule, reader, matches).match(
                    detail.tree, entry.ies
                )
            case JSONMatching():
                _JSONMatcher(rule, reader, matches).match(
                    detail.tree, entry.ies
                )
    tree = _set_ids(detail.tree, matches)
    if tree is detail.tree:
        return detail
    return detail.model_copy(update={"tree": tree})


def _set_ids(
    nodes: tuple[DetailNode, ...], matches: _Matches
) -> tuple[DetailNode, ...]:
    """Return the nodes with their IDs, or the same tuple without a change."""
    result = []
    for node in nodes:
        update: dict[str, object] = {}
        found = matches.get(id(node))
        if node.spec_ie != found:
            update["spec_ie"] = found
        if node.children:
            children = _set_ids(node.children, matches)
            if children is not node.children:
                update["children"] = children
        result.append(node.model_copy(update=update) if update else node)
    if all(new is old for new, old in zip(result, nodes, strict=True)):
        return nodes
    return tuple(result)


@dataclass(frozen=True, slots=True)
class _ByteReader:
    """The bytes of the nodes, which do not depend on the words in labels."""

    sources: Mapping[int, bytes]

    def read(self, node: DetailNode) -> bytes:
        """Return the bytes of a node, or none when it has no place."""
        if node.source is None or node.offset is None:
            return b""
        end = node.offset + (node.length or 0)
        return self.sources[node.source][node.offset : end]

    def read_from(self, node: DetailNode, offset: int, length: int) -> bytes:
        """Return bytes of the same source as those of a node."""
        return self.sources[node.source or 0][offset : offset + length]


@dataclass(frozen=True, slots=True)
class _CodeMatcher:
    rule: CodeMatching
    reader: _ByteReader
    matches: _Matches

    def match(self, nodes: Sequence[DetailNode], ies: Sequence[SpecIE]) -> None:
        """Match one level of the entry with the nodes of a message or IE."""
        if not ies:
            return
        by_code = self._map_codes(ies)
        by_name = self._map_names(ies)
        around = []
        has_part = False
        for node in nodes:
            code = self._read_code(node)
            if code is not None:
                ie = by_code.get(code)
                found = self._find_value(node)
            else:
                ie = by_name.get(node.field or "")
                found = node
            if ie is not None:
                self.matches[id(found)] = ie.id
                self.match(found.children or (), ie.children)
                has_part = True
            elif code is None and node.kind is not NodeKind.PROTO:
                around.append(node)
        # A node beside a part of this level is not a node around the parts.
        if not has_part:
            for node in around or nodes:
                if self._read_code(node) is None:
                    self.match(node.children or (), ies)

    def _map_codes(
        self, ies: Sequence[SpecIE]
    ) -> dict[tuple[int | None, ...], SpecIE]:
        codes: dict[tuple[int | None, ...], SpecIE] = {}
        for ie in ies:
            code = tuple(_read_attribute(ie, part) for part in self.rule.code)
            if code[0] is not None:
                # Two IEs can have one code, and then the first one counts.
                codes.setdefault(code, ie)
        return codes

    def _map_names(self, ies: Sequence[SpecIE]) -> dict[str, SpecIE]:
        prefix = self.rule.name_prefix
        if prefix is None:
            return {}
        parts = [
            ie for ie in ies if _read_attribute(ie, self.rule.code[0]) is None
        ]
        types = Counter(ie.type for ie in parts)
        names = {hint: ie for ie in parts for hint in ie.field_hints}
        for word, ie in (
            *((ie.id, ie) for ie in parts),
            # The dissector uses the name of the type for some parts.
            *((ie.type, ie) for ie in parts if types[ie.type] == 1),
        ):
            if word is not None:
                name = prefix + word.replace("-", "_").replace(" ", "_")
                names.setdefault(name, ie)
                names.setdefault(f"{name}_element", ie)
        return names

    def _read_code(self, node: DetailNode) -> tuple[int | None, ...] | None:
        """Return the code of the IE of this node, or None without one."""
        children = node.children or ()
        code = tuple(
            next(
                (
                    self._read_number(child, part)
                    for child in children
                    if child.field == part.field
                ),
                None,
            )
            for part in self.rule.code
        )
        return None if code[0] is None else code

    def _read_number(self, node: DetailNode, part: CodePart) -> int:
        number = int.from_bytes(self.reader.read(node))
        return part.normalize(
            number if part.mask is None else number & part.mask
        )

    def _find_value(self, node: DetailNode) -> DetailNode:
        for child in node.children or ():
            if child.field in self.rule.value_fields:
                return next(
                    (
                        item
                        for item in child.children or ()
                        if item.kind is NodeKind.FIELD
                    ),
                    child,
                )
        return node


@dataclass(frozen=True, slots=True)
class _OctetMatcher:
    rule: OctetMatching
    reader: _ByteReader
    matches: _Matches

    def match(self, nodes: Sequence[DetailNode], ies: Sequence[SpecIE]) -> None:
        """Match the IEs of a NAS message, from its first octet to its end."""
        ordered = [ie for ie in ies if _get_iei(ie) is None]
        siblings, start = self._find_start(nodes, ordered)
        if start is None:
            return
        octet = start
        is_high = False
        for ie in ordered:
            here = [node for node in siblings if node.offset == octet]
            if not here:
                # The message ends here, or has an IE that nobody can read.
                return
            is_half = _get_text(ie, "length") == _HALF_OCTET
            if is_half:
                here = [
                    node for node in here if _is_in_half(node, is_high=is_high)
                ]
            if here:
                self.matches[id(self._choose(here))] = ie.id
            if is_half and not is_high:
                is_high = True
                continue
            is_high = False
            size = 1 if is_half else self._read_size(siblings[0], octet, ie)
            if size is None:
                return
            octet += size
        self._match_optional(siblings, octet, ies)

    def _find_start(
        self, nodes: Sequence[DetailNode], ordered: Sequence[SpecIE]
    ) -> tuple[Sequence[DetailNode], int | None]:
        """Return the nodes beside the message type, and the first octet."""
        level: list[Sequence[DetailNode]] = [nodes]
        while level:
            for siblings in level:
                for node in siblings:
                    if (
                        node.field in self.rule.message_type_fields
                        and node.offset is not None
                    ):
                        before = self._count_octets_before_type(ordered)
                        return siblings, node.offset - before
            level = [
                node.children
                for siblings in level
                for node in siblings
                if node.children
            ]
        # One message is so short that it has no message type.
        siblings = nodes[0].children or () if nodes else ()
        return siblings, siblings[0].offset if siblings else None

    def _count_octets_before_type(self, ordered: Sequence[SpecIE]) -> int:
        halves = 0
        for ie in ordered:
            if ie.type == self.rule.message_type:
                break
            length = _get_text(ie, "length")
            halves += 1 if length == _HALF_OCTET else 2 * int(length)
        return halves // 2

    def _choose(self, nodes: Sequence[DetailNode]) -> DetailNode:
        """Return the node of an IE that can have several fields."""
        real = [
            node for node in nodes if node.field not in self.rule.spare_fields
        ]
        return max(
            real or nodes,
            # `max` returns the first of several nodes that are equal.
            key=lambda node: (node.field is None, _count_bits(node)),
        )

    def _read_size(
        self, node: DetailNode, octet: int, ie: SpecIE
    ) -> int | None:
        count = _LENGTH_OCTETS.get(_get_text(ie, "format"))
        if count is not None:
            size = self.reader.read_from(node, octet, count)
            return count + int.from_bytes(size)
        length = _get_text(ie, "length")
        return int(length) if length.isdecimal() else None

    def _match_optional(
        self, siblings: Sequence[DetailNode], octet: int, ies: Sequence[SpecIE]
    ) -> None:
        by_iei = {iei: ie for ie in ies if (iei := _get_iei(ie)) is not None}
        for node in siblings:
            if node.offset is None or node.offset < octet:
                continue
            octet = node.offset + max(node.length or 0, 1)
            iei = self.reader.read_from(node, node.offset, 1).hex().upper()
            ie = by_iei.get(iei) or by_iei.get(f"{iei[:1]}-")
            if ie is not None:
                self.matches[id(node)] = ie.id


@dataclass(frozen=True, slots=True)
class _JSONMatcher:
    rule: JSONMatching
    reader: _ByteReader
    matches: _Matches

    def match(self, nodes: Sequence[DetailNode], ies: Sequence[SpecIE]) -> None:
        """Match the body of a message of a service."""
        self._match_members(nodes, ies, 0)
        self._match_parts(nodes, ies)

    def _match_members(
        self, nodes: Sequence[DetailNode], ies: Sequence[SpecIE], maps: int
    ) -> None:
        """Match the members of an object, or of the objects of a list.

        Args:
            nodes: The nodes with the object.
            ies: The IEs of this level.
            maps: Number of levels whose keys are values, not names.
        """
        if not ies:
            return
        members = [
            (self._read_key(node), node)
            for node in _find_nodes(nodes, self.rule.member_field)
        ]
        if maps:
            for _, node in members:
                self._match_members(node.children or (), ies, maps - 1)
            return
        by_name = _open_branches(ies, {key for key, _ in members})
        for key, node in members:
            ie = by_name.get(key)
            if ie is not None:
                self.matches[id(self._find_value(node))] = ie.id
                self._match_members(
                    node.children or (),
                    ie.children,
                    (ie.type or "").count(_MAP_TYPE),
                )

    def _read_key(self, member: DetailNode) -> str:
        for node in member.children or ():
            if node.field == self.rule.key_field:
                return str(json.loads(self.reader.read(node)))
        return ""

    def _find_value(self, member: DetailNode) -> DetailNode:
        """Return the node with the value, or the member around a group."""
        for node in member.children or ():
            if (
                node.kind is NodeKind.FIELD
                and node.field != self.rule.key_field
            ):
                return member if node.field in self.rule.group_fields else node
        return member

    def _match_parts(
        self, nodes: Sequence[DetailNode], ies: Sequence[SpecIE]
    ) -> None:
        """Match the binary parts of the body, by their content type."""
        waiting = [
            (kind, ie)
            for ie in _list_plain_ies(ies)
            if (kind := _get_text(ie, "content_type"))
        ]
        for part in _find_nodes(nodes, self.rule.part_field):
            header = b"".join(
                self.reader.read(node)
                for node in part.children or ()
                if node.field == self.rule.part_type_field
            )
            for item in waiting:
                if item[0].encode() in header:
                    self.matches[id(part)] = item[1].id
                    waiting.remove(item)
                    break


def _open_branches(ies: Sequence[SpecIE], keys: set[str]) -> dict[str, SpecIE]:
    """Return the IEs that can be members of one object, by their name.

    A branch is a form that the object can have. The form that has the most
    of the members goes first.
    """
    names = {
        ie.id: ie
        for ie in ies
        if not _get_text(ie, "branch") and not _get_text(ie, "in")
    }
    branches = [
        _open_branches(ie.children, keys)
        for ie in ies
        if _get_text(ie, "branch")
    ]
    # `sorted` keeps the order of the spec among equal branches.
    for branch in sorted(
        branches, key=lambda item: len(item.keys() & keys), reverse=True
    ):
        for name, ie in branch.items():
            names.setdefault(name, ie)
    return names


def _list_plain_ies(ies: Sequence[SpecIE]) -> Iterator[SpecIE]:
    for ie in ies:
        if _get_text(ie, "branch"):
            yield from _list_plain_ies(ie.children)
        else:
            yield ie


def _find_nodes(
    nodes: Sequence[DetailNode], field: str
) -> Iterator[DetailNode]:
    """Return the nodes of a field, but none inside another one."""
    for node in nodes:
        if node.field == field:
            yield node
        else:
            yield from _find_nodes(node.children or (), field)


def _is_in_half(node: DetailNode, *, is_high: bool) -> bool:
    bits = _read_bits(node)
    if bits is None:
        return False
    high, low = bits.split(" ")
    used = high if is_high else low
    return used != "...." and (low if is_high else high) == "...."


def _count_bits(node: DetailNode) -> int:
    bits = _read_bits(node)
    return 8 if bits is None else sum(bit in "01" for bit in bits)


def _read_bits(node: DetailNode) -> str | None:
    """Return the bits of a field, or of the first field in a group."""
    found = _BITS.match(node.label)
    if found is not None:
        return found[0]
    if node.field is None and node.children:
        return _read_bits(node.children[0])
    return None


def _read_attribute(ie: SpecIE, part: CodePart) -> int | None:
    """Return a part of the code that the entry gives to an IE."""
    value = getattr(ie.attrs, part.attr, None)
    return part.normalize(value) if isinstance(value, int) else None


def _get_text(ie: SpecIE, name: str) -> str:
    return str(getattr(ie.attrs, name, None) or "")


def _get_iei(ie: SpecIE) -> str | None:
    return _get_text(ie, "iei").upper() or None
