"""Layer one of the privacy filter: replace what the catalogue names (C.9.4).

A message detail has a value in two places, the labels of the tree and the
bytes of the data sources. Both get the same false value. The decisions that
the SAD leaves open are in ADR-PSIM-055.

This layer knows only the values in the catalogue. The scan for all other
places is layer two, in `leak_scanner.py`.
"""

import re
from collections.abc import Collection, Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from typing import Final

from psim_core.model.message_detail import (
    DetailNode,
    MessageDetail,
    MessageSummary,
    PrivacyMark,
)
from psim_core.model.privacy_rules import (
    REMOVED_KINDS,
    FieldChoice,
    PrivacyRules,
    ValueKind,
)
from psim_core.model.vocabulary import PrivacyProfile
from psim_core.publication.false_values import (
    NO_HINTS,
    REMOVED_TEXT,
    FalseValue,
    FalseValueReader,
    ValueHints,
    parse_address,
)
from psim_core.publication.label_rewriter import (
    LabelRewriter,
    read_bit_length,
    read_bit_number,
)
from psim_core.publication.masked_bytes import MaskedBytes, MaskedSources
from psim_core.publication.pseudonyms import PseudonymMapper
from psim_core.publication.real_values import RealValue

# A shorter text can be another value by chance.
_CLEAR_TEXT: Final = 6
_SHORTEST_TEXT: Final = 3
_IMEISV: Final = re.compile(r"(?<![0-9])[0-9]{16}(?![0-9])")
_CODE: Final = re.compile(r"\(([0-9]+)\)\s*$")
_LAST_NUMBER: Final = re.compile(r"([0-9]+)\s*$")
_DESCRIPTION: Final = re.compile(r" \[bit length .*$")
# These have no true value for a person to see.
_WITHOUT_FALSE_VALUE: Final = REMOVED_KINDS | {ValueKind.DERIVED}


@dataclass(slots=True, eq=False)
class _Item:
    """A node of the tree, with its place in the tree."""

    node: DetailNode
    parent: _Item | None
    children: list[_Item] = field(default_factory=list)
    is_masked: bool = False
    # The short texts of the value, which count only near this node.
    short_pairs: dict[str, str] = field(default_factory=dict)

    @property
    def place(self) -> tuple[int, int, int] | None:
        """The block, the start and the end of the bytes."""
        node = self.node
        if node.source is None or node.offset is None or not node.length:
            return None
        return node.source, node.offset, node.offset + node.length

    @property
    def value(self) -> str:
        """The label without the name of the field."""
        name, separator, value = self.node.label.partition(": ")
        return _DESCRIPTION.sub("", value if separator else name)

    def iterate(self) -> Iterator[_Item]:
        """Return this node and all nodes below it."""
        yield self
        for child in self.children:
            yield from child.iterate()

    def iterate_parents(self) -> Iterator[_Item]:
        """Return the nodes around this one, the nearest first."""
        parent = self.parent
        while parent is not None:
            yield parent
            parent = parent.parent


@dataclass(frozen=True, slots=True)
class _Claim:
    """A node with a value that the catalogue names."""

    item: _Item
    kind: ValueKind
    text: str
    hints: ValueHints = NO_HINTS


class MessageFilter:
    """Replace the values of the messages of one pack."""

    def __init__(
        self,
        secret: bytes,
        rules: PrivacyRules,
        details: Collection[MessageDetail],
    ) -> None:
        """Learn from all messages of the pack.

        Args:
            secret: The secret of the trace.
            rules: The catalogue.
            details: All messages of the pack. One message can show how long
                an MNC is, or a full IMEISV that another one hides in part.
        """
        self._finder = _ClaimFinder(rules)
        networks: set[str] = set()
        devices: set[str] = set()
        addresses: set[str] = set()
        for detail in details:
            roots = _build_items(detail.tree)
            networks |= self._finder.list_networks(roots)
            for claim in self._finder.find(roots):
                if claim.kind is ValueKind.DEVICE:
                    devices |= set(_IMEISV.findall(claim.text))
                elif claim.kind is ValueKind.UE_ADDRESS:
                    address, _ = parse_address(claim.text)
                    if address is not None:
                        addresses.add(str(address))
        self._values = FalseValueReader(
            PseudonymMapper(secret, rules, networks),
            rules,
            known_devices=frozenset(devices),
            ue_addresses=frozenset(addresses),
        )
        self._keys: dict[RealValue, None] = {}

    def list_real_values(self) -> tuple[RealValue, ...]:
        """Return the real values that this filter replaced until now."""
        return (*self._values.list_real_values(), *self._keys)

    def apply(
        self, detail: MessageDetail, profile: PrivacyProfile
    ) -> MessageDetail:
        """Return the message as a pack with this profile shows it.

        A `raw` pack keeps the identifiers. It loses only the keys and what
        people send to each other.

        Raises:
            InputDataError: Two real values have one false value.
        """
        is_raw = profile is PrivacyProfile.RAW
        roots = _build_items(detail.tree)
        sources = MaskedSources(detail.sources)
        items = [item for root in roots for item in root.iterate()]
        for item in items:
            if item.place:
                sources.cover(*item.place)
        if is_raw:
            _cover_carriers(detail, sources, roots)
        pairs = self._replace_values(roots, sources, is_raw=is_raw)
        for root in roots:
            _carry_changes(root, sources)
        sources.hide_unknown()
        sources.follow_changed()
        labels = LabelRewriter(pairs)
        with_short_pairs = [item for item in items if item.short_pairs]
        carrier = detail.carrier
        summary = detail.summary
        frame = detail.frame
        if not is_raw:
            carrier = tuple(self._change_carrier(n, labels) for n in carrier)
            summary = self._change_summary(summary)
            ts = self._values.shift_frame_time(frame.ts)
            frame = frame.model_copy(update={"ts": ts})
        return detail.model_copy(
            update={
                "frame": frame,
                "summary": summary,
                "sources": sources.list_sources(),
                "carrier": carrier,
                "tree": tuple(
                    _build_node(root, labels, sources, with_short_pairs)
                    for root in roots
                ),
                "privacy": PrivacyMark(
                    profile=profile, masked=sources.list_ranges()
                ),
            }
        )

    def change_server_name(self, name: str) -> str:
        """Return the false name of a server, as the messages show it."""
        found = self._values.read(ValueKind.NODE_NAME, name)
        return REMOVED_TEXT if found is None else found.texts[name]

    def _replace_values(
        self, roots: list[_Item], sources: MaskedSources, *, is_raw: bool
    ) -> dict[str, str]:
        """Change the bytes, and return the texts for the labels."""
        pairs: dict[str, str] = {}
        removed = []
        for claim in self._finder.find(roots):
            if claim.kind in _WITHOUT_FALSE_VALUE:
                if claim.kind in REMOVED_KINDS or not is_raw:
                    removed.append(claim)
                if claim.kind is ValueKind.KEY:
                    self._keys[RealValue(claim.kind, claim.text)] = None
                continue
            if is_raw:
                continue
            value = self._values.read(claim.kind, claim.text, claim.hints)
            if value is not None:
                self._write_value(claim, value, sources, pairs)
            elif not self._write_spans(claim, sources, pairs):
                removed.append(claim)
        # The pattern wins when a value with a false form has the same bytes.
        for claim in removed:
            _remove_value(claim, sources, pairs)
        return pairs

    @staticmethod
    def _write_value(
        claim: _Claim,
        value: FalseValue,
        sources: MaskedSources,
        pairs: dict[str, str],
    ) -> None:
        changed = {k: v for k, v in value.texts.items() if k != v}
        if not changed:
            return
        item = claim.item
        item.is_masked = True
        for real, false in changed.items():
            # The same small number can be a TEID or a counter elsewhere.
            if value.bits is None and _is_clear(real):
                pairs.setdefault(real, false)
            else:
                item.short_pairs[real] = false
        if item.place:
            source, start, end = item.place
            block = sources.blocks[source]
            if not _write_bytes(block, start, end, value):
                block.hide(start, end)

    def _write_spans(
        self, claim: _Claim, sources: MaskedSources, pairs: dict[str, str]
    ) -> bool:
        """Change the values inside a text.

        Returns:
            Whether the text is safe now. Without a known form in it, a text
            that must be one value is not.
        """
        spans = self._values.find_spans(claim.text)
        if not spans:
            return claim.kind is ValueKind.COMPOSITE
        item = claim.item
        for span in spans:
            real = claim.text[span.start : span.end]
            if real == span.false:
                continue
            item.is_masked = True
            pairs.setdefault(*span.whole)
            if _is_clear(real) and real not in span.whole:
                item.short_pairs[real] = span.false
        if item.is_masked and item.place:
            source, start, end = item.place
            block = sources.blocks[source]
            # One byte is one character, so the places are the same.
            text = block.old[start:end].decode("latin-1")
            found = self._values.find_spans(text)
            for span in found:
                real = text[span.start : span.end]
                _write_text(block, start + span.start, real, span.false)
            if not found:
                block.hide(start, end)
        return True

    def _change_carrier(
        self, node: DetailNode, labels: LabelRewriter
    ) -> DetailNode:
        label = labels.rewrite(self._change_text(node.label), {})
        return node.model_copy(update={"label": label})

    def _change_text(self, text: str) -> str:
        """Change each value in a text, and each copy of it."""
        spans = self._values.find_spans(text)
        pairs = {text[span.start : span.end]: span.false for span in spans}
        return LabelRewriter(pairs).rewrite(text, {})

    def _change_summary(self, summary: MessageSummary) -> MessageSummary:
        """Show the name of each node in the place of its address."""
        update = {
            end: name if name is not None else self._change_text(address)
            for end, name, address in (
                ("src", summary.src_node, summary.src),
                ("dst", summary.dst_node, summary.dst),
            )
            if address is not None
        }
        return summary.model_copy(update=update)


class _ClaimFinder:
    """Find the nodes that the catalogue names."""

    def __init__(self, rules: PrivacyRules) -> None:
        self._rules = rules
        self._kinds = {
            name: kind for kind, names in rules.fields.items() for name in names
        }
        self._choices = {choice.field: choice for choice in rules.choices}

    def find(self, roots: Iterable[_Item]) -> Iterator[_Claim]:
        """Return each value, in the order of the tree."""
        for root in roots:
            for item in root.iterate():
                claim = self._read(item)
                if claim is not None:
                    yield claim

    def list_networks(self, roots: Iterable[_Item]) -> set[str]:
        """Return the PLMNs that the fields of the dissector show."""
        found = set()
        for root in roots:
            for item in root.iterate():
                network = self._read_network(item)
                if network is not None:
                    found.add(network)
        return found

    def _read(self, item: _Item) -> _Claim | None:
        name = item.node.field
        if name is None:
            return None
        if name in self._rules.member_paths:
            claim = self._read_member(item)
            if claim is not None:
                return claim
        if name in self._rules.without_network:
            return self._read_msin(item)
        choice = self._choices.get(name)
        kind = (
            self._kinds.get(name)
            if choice is None
            else _read_choice(item, choice)
        )
        if kind is ValueKind.CELL:
            return self._read_cell(item)
        return None if kind is None else _Claim(item, kind, item.value)

    def _read_msin(self, item: _Item) -> _Claim:
        for parent in item.iterate_parents():
            network = self._read_network(parent)
            if network is not None:
                hints = ValueHints(network=network)
                return _Claim(item, ValueKind.SUBSCRIBER, item.value, hints)
        # An MSIN alone has no common form with the full IMSI.
        return _Claim(item, ValueKind.DERIVED, item.value)

    def _read_cell(self, item: _Item) -> _Claim:
        label = item.node.label
        name = item.node.field or ""
        bits = read_bit_length(label) or self._rules.bit_lengths.get(name)
        text = read_bit_number(label) or item.value
        return _Claim(item, ValueKind.CELL, text, ValueHints(bits=bits))

    def _read_member(self, item: _Item) -> _Claim | None:
        path, value = _split_member(item)
        kind = self._rules.find_member_kind(path)
        if kind is None:
            return None
        if kind is not ValueKind.CELL:
            return _Claim(item, kind, value)
        bits = self._read_member_bits(item, path) or 4 * len(value)
        hints = ValueHints(bits=bits, is_hexadecimal=True)
        return _Claim(item, kind, value, hints)

    def _read_member_bits(self, item: _Item, path: str) -> int | None:
        """Return the length from the member beside this one."""
        before, _, name = path.rpartition("/")
        other = self._rules.member_bit_lengths.get(name)
        if other is None or item.parent is None or item.parent.parent is None:
            return None
        for near in item.parent.parent.iterate():
            if near.node.field in self._rules.member_paths:
                place, value = _split_member(near)
                if place == f"{before}/{other}" and value.isdecimal():
                    return int(value)
        return None

    def _read_network(self, parent: _Item) -> str | None:
        """Return the PLMN whose two parts are directly below a node."""
        for rule in self._rules.networks:
            codes = {
                child.node.field: _read_code(child) for child in parent.children
            }
            country, network = codes.get(rule.country), codes.get(rule.network)
            if country and network:
                return country + network
        return None


def _build_items(
    nodes: Iterable[DetailNode], parent: _Item | None = None
) -> list[_Item]:
    items = []
    for node in nodes:
        item = _Item(node, parent)
        item.children = _build_items(node.children or (), item)
        items.append(item)
    return items


def _split_member(item: _Item) -> tuple[str, str]:
    path, _, value = item.value.partition(":")
    return path, value


def _read_code(item: _Item) -> str | None:
    """Return the number of a label such as `Name: Text (12)`."""
    label = item.node.label
    found = _CODE.search(label) or _LAST_NUMBER.search(label)
    return found[1] if found else None


def _read_choice(item: _Item, choice: FieldChoice) -> ValueKind:
    """Return the kind that the nearest field of the choice gives."""
    for parent in item.iterate_parents():
        for near in parent.iterate():
            if near.node.field == choice.by:
                kind = choice.kinds.get(_read_code(near) or "")
                return kind or ValueKind.DERIVED
    return ValueKind.DERIVED


def _is_clear(text: str) -> bool:
    return len(text) >= _CLEAR_TEXT and bool(text.strip("0"))


def _write_bytes(
    block: MaskedBytes, start: int, end: int, value: FalseValue
) -> bool:
    """Write the false value in the code that the real one has.

    Returns:
        `False` when the bytes have no form of the value that is known.
    """
    old = block.old[start:end]
    for real, false in value.texts.items():
        place = old.find(real.encode())
        if place >= 0 and len(real) >= _SHORTEST_TEXT:
            _write_text(block, start + place, real, false)
            return True
    if value.data is not None:
        real_data, false_data = value.data
        place = old.find(real_data)
        if place >= 0:
            block.write(start + place, false_data)
            return True
        if real_data.startswith(old):
            # A prefix of version 6 has only its first bytes.
            block.write(start, false_data[: len(old)])
            return True
    if value.digits is not None:
        return _write_half_bytes(block, start, old, value.digits)
    if value.bits is not None:
        return _write_bits(block, start, old, value.bits)
    return False


def _write_text(block: MaskedBytes, start: int, real: str, false: str) -> None:
    if len(real) == len(false):
        block.write(start, false.encode("latin-1"))
    else:
        block.hide(start, start + len(real))


def _write_half_bytes(
    block: MaskedBytes, start: int, old: bytes, digits: tuple[str, str]
) -> bool:
    """Write digits with one half byte for each (BCD)."""
    real, false = digits
    for turn in (_swap_half_bytes, str):
        text = turn(old.hex())
        place = text.find(real.lower())
        if place >= 0:
            changed = text[:place] + false.lower() + text[place + len(real) :]
            _write_part(block, start, bytes.fromhex(turn(changed)), old)
            return True
    return False


def _write_bits(
    block: MaskedBytes, start: int, old: bytes, bits: tuple[str, str]
) -> bool:
    """Write a number that fills the bytes from the left or from the right."""
    real, false = bits
    size = 8 * len(old)
    if size < len(real):
        return False
    text = f"{int.from_bytes(old):0{size}b}"
    for place in (0, size - len(real)):
        if text[place : place + len(real)] == real:
            changed = text[:place] + false + text[place + len(real) :]
            data = int(changed, 2).to_bytes(len(old))
            _write_part(block, start, data, old)
            return True
    return False


def _write_part(
    block: MaskedBytes, start: int, data: bytes, old: bytes
) -> None:
    """Write only the changed bytes: a node can hold several values."""
    changed = [i for i, byte in enumerate(data) if byte != old[i]]
    if changed:
        first, last = changed[0], changed[-1] + 1
        block.write(start + first, data[first:last])


def _swap_half_bytes(text: str) -> str:
    return "".join(text[i + 1] + text[i] for i in range(0, len(text), 2))


def _remove_value(
    claim: _Claim, sources: MaskedSources, pairs: dict[str, str]
) -> None:
    item = claim.item
    item.is_masked = True
    text = claim.text
    if claim.text != item.node.label:
        if _is_clear(text):
            pairs[text] = REMOVED_TEXT
        else:
            item.short_pairs[text] = REMOVED_TEXT
    if claim.kind in REMOVED_KINDS:
        # The nodes below show parts of the value.
        item.children.clear()
    if not item.place:
        return
    source, start, end = item.place
    block = sources.blocks[source]
    place = block.old[start:end].find(text.encode())
    if text and place >= 0:
        # The quotes of a JSON body stay, so a person can still read it.
        start, end = start + place, start + place + len(text.encode())
    block.hide(start, end)


def _cover_carriers(
    detail: MessageDetail, sources: MaskedSources, roots: Iterable[_Item]
) -> None:
    """Keep the headers below the message in a `raw` pack."""
    messages = [root.place for root in roots if root.place]
    for node in detail.carrier:
        if node.source is None or node.offset is None or not node.length:
            continue
        end = node.offset + node.length
        # The layer of the whole frame has the message in it.
        if not any(
            source == node.source and start < end and node.offset < stop
            for source, start, stop in messages
        ):
            sources.cover(node.source, node.offset, end)


def _carry_changes(item: _Item, sources: MaskedSources) -> None:
    """Repeat a change in the block that the bytes were taken from."""
    for child in item.children:
        _carry_changes(child, sources)
    if not item.place:
        return
    outer = next((p.place for p in item.iterate_parents() if p.place), None)
    if outer is None or outer[0] == item.place[0]:
        return
    source, start, end = item.place
    if sources.blocks[source].is_changed(start, end):
        length = read_bit_length(item.node.label)
        sources.carry(item.place, outer, length)


def _build_node(
    item: _Item,
    labels: LabelRewriter,
    sources: MaskedSources,
    others: Collection[_Item],
) -> DetailNode:
    old = new = b""
    if item.place:
        source, start, end = item.place
        block = sources.blocks[source]
        old, new = block.old[start:end], bytes(block.new[start:end])
    update: dict[str, object] = {
        "label": labels.rewrite(
            item.node.label, _list_near_pairs(item, others), old, new
        )
    }
    if item.is_masked:
        update["masked"] = True
    if item.children:
        update["children"] = tuple(
            _build_node(child, labels, sources, others)
            for child in item.children
        )
    elif item.node.children:
        update["children"] = None
    return item.node.model_copy(update=update)


def _list_near_pairs(
    item: _Item, others: Collection[_Item]
) -> Mapping[str, str]:
    """Return the short texts of the node, and of those that it repeats."""
    pairs: dict[str, str] = {}
    for other in others:
        if not _is_near(item, other):
            continue
        for real, false in other.short_pairs.items():
            if other is item or len(real) >= _SHORTEST_TEXT:
                pairs.setdefault(real, false)
    return pairs


def _is_near(item: _Item, other: _Item) -> bool:
    if other is item or item in other.iterate_parents():
        return True
    if item.place is None or other.place is None:
        return False
    source, start, end = item.place
    near, first, last = other.place
    return source == near and start < last and first < end
