"""Divide the values of a frame among its PDUs, without its tree (C.4.5).

`tshark -T fields` writes the values of a field in the order of the frame, but
not the PDU of each value. The rules `lists` of a protocol say which PDUs have
a field. When the numbers do not fit these rules, the frame needs its tree.
"""

from collections.abc import Sequence
from itertools import accumulate
from typing import Final

from psim_core.decoding.raw_pdu import FieldRequest, FieldValues, RawPDU
from psim_core.model.dissection_rules import DissectionRules, PDUProtocol
from psim_core.model.frame_lists import (
    FrameLists,
    ListedBody,
    ListedNames,
    ProtocolLists,
)
from psim_core.model.vocabulary import DecodeQuality

NUMBER_FIELD: Final = "frame.number"
# tshark counts the values in each body but the last one, which has the rest.
# Each more body costs one more field. Frames of the lab have three bodies.
_BODIES_MAX: Final = 5

# The fields of one PDU.
type _Values = dict[str, tuple[str, ...]]


def list_helper_fields(
    rules: DissectionRules, frame_lists: FrameLists
) -> tuple[str, ...]:
    """Return all fields that `read_listed_frame` needs.

    For the name of a protocol, tshark writes one value for each of its nodes
    in the tree.
    """
    if not frame_lists.protocols:
        return ()
    return (
        *frame_lists.list_fields(),
        *(
            _build_body_count(lists.body, number)
            for lists in frame_lists.protocols
            for number in range(1, _BODIES_MAX)
        ),
        *(protocol.name for protocol in rules.protocols),
    )


def build_length_field(protocol: PDUProtocol) -> str:
    """Return an expression for the bytes of each layer of a protocol."""
    return f"len({protocol.name})"


def _read_lengths(
    row: FieldValues, protocol: PDUProtocol, count: int
) -> tuple[int | None, ...]:
    """Return the bytes of each PDU, or None for each when it is not clear.

    A layer without a PDU, such as the start of an HTTP/2 connection, comes
    before the PDUs.
    """
    values = row.get(build_length_field(protocol), ())[-count:]
    if len(values) != count:
        return (None,) * count
    return tuple(int(value) for value in values)


def read_length(row: FieldValues, protocol: PDUProtocol) -> int | None:
    """Return the bytes of the only PDU of a protocol.

    The dissector can find more layers in its content, which are a guess when
    the content is ciphered. So the first layer is the PDU.
    """
    values = row.get(build_length_field(protocol), ())
    return int(values[0]) if values else None


def read_listed_frame(  # noqa: PLR0913 - all that is known of a frame
    row: FieldValues,
    layers: Sequence[str],
    protocols: Sequence[PDUProtocol],
    request: FieldRequest,
    lists: ProtocolLists,
    *,
    undecoded_count: int,
) -> tuple[RawPDU, ...] | None:
    """Return the PDUs of a frame, or None when they need its tree.

    Args:
        row: The values of the frame.
        layers: The names of all its layers, from outside to inside.
        protocols: The protocols of its PDUs, in the order of the layers.
        request: The fields that the caller wants.
        lists: The rules of the first protocol.
        undecoded_count: The number of remarks about a part that is not
            decoded.
    """
    outer, *inner = protocols
    body = lists.body
    pdus = _divide_fields(row, outer, lists, request)
    if pdus is None:
        return None
    ends = [
        sub
        for sub, values in enumerate(pdus)
        if values.get(body.end_field) == (body.end_value,)
    ]
    if (
        not _add_bodies(row, layers, body, pdus, ends)
        # The remarks must be about the body, and there must be one body.
        or undecoded_count != len(row.get(body.remark_field, ()))
        or (undecoded_count and len(ends) != 1)
        # A PDU in a body gets the next sub index, so the body must be last.
        or (inner and ends != [len(pdus) - 1])
        or not _are_single_pdus(row, inner, request)
    ):
        return None

    lengths = _read_lengths(row, outer, len(pdus))
    for protocol in inner:
        lengths += (read_length(row, protocol),)

    def build(
        sub: int, parent: int | None, name: str, values: FieldValues
    ) -> RawPDU:
        is_partial = undecoded_count > 0 and sub in ends
        return RawPDU(
            frame=int(row[NUMBER_FIELD][0]),
            sub=sub,
            parent_sub=parent,
            protocol=name,
            is_ciphered=False,
            is_malformed=False,
            decode_quality=(
                DecodeQuality.PARTIAL if is_partial else DecodeQuality.FULL
            ),
            carrier={n: row[n] for n in request.carrier if n in row},
            fields={
                n: values[n]
                for n in request.by_protocol.get(name, ())
                if n in values
            },
            length=lengths[sub],
        )

    return (
        *(build(sub, None, outer.name, v) for sub, v in enumerate(pdus)),
        *(
            build(len(pdus) + index, ends[0], protocol.name, row)
            for index, protocol in enumerate(inner)
        ),
    )


def _build_body_count(body: ListedBody, number: int) -> str:
    """Return an expression that tshark takes in the place of a field.

    The number after `#` is that of the layer, among those of its protocol.
    """
    return f"count({body.field}#{number})"


def _divide_fields(
    row: FieldValues,
    protocol: PDUProtocol,
    lists: ProtocolLists,
    request: FieldRequest,
) -> list[_Values] | None:
    """Return the values of each PDU without its body."""
    kind_field = protocol.message_fields[0]
    kinds = row[kind_field]
    pdus: list[_Values] = [{kind_field: (kind,)} for kind in kinds]
    for field in lists.fields:
        values = row.get(field.name, ())
        if not values:
            continue
        owners = _find_owners(pdus, kinds, field.kinds)
        if len(owners) == 1:
            owners[0][field.name] = values
            continue
        if field.label is not None:
            labels = _divide_names(
                row, lists.names, lists.names.name_field, len(owners)
            )
            owners = [
                pdu
                for pdu, names in zip(owners, labels, strict=True)
                for _ in range(names.count(field.label))
            ]
        if len(owners) != len(values):
            return None
        for pdu, value in zip(owners, values, strict=True):
            pdu[field.name] = (*pdu.get(field.name, ()), value)
    wanted = request.by_protocol.get(protocol.name, ())
    name_fields = (lists.names.name_field, lists.names.value_field)
    named = _find_owners(pdus, kinds, lists.names.kinds)
    if any(
        name in wanted
        and name in row
        and not _add_names(row, lists.names, name, named)
        for name in name_fields
    ):
        return None
    known = {
        kind_field,
        *name_fields,
        lists.body.field,
        *(f.name for f in lists.fields),
    }
    if any(name in row and name not in known for name in wanted):
        return None
    return pdus


def _find_owners(
    pdus: Sequence[_Values], kinds: Sequence[str], wanted: Sequence[str]
) -> list[_Values]:
    """Return the PDUs of the wanted kinds. Without any, return all."""
    return [
        pdu
        for pdu, kind in zip(pdus, kinds, strict=True)
        if not wanted or kind in wanted
    ]


def _add_names(
    row: FieldValues,
    names: ListedNames,
    field: str,
    owners: Sequence[_Values],
) -> bool:
    """Give each PDU its names, or their values.

    Returns:
        False when they do not fit.
    """
    labels = _divide_names(row, names, field, len(owners))
    for pdu, found in zip(owners, labels, strict=True):
        pdu[field] = found
    return any(labels)


def _divide_names(
    row: FieldValues, names: ListedNames, field: str, owner_count: int
) -> list[tuple[str, ...]]:
    """Return the names in each PDU, or none when the numbers do not fit.

    `field` is that of the names, or that of their values.
    """
    found = row.get(field, ())
    counts = [int(count) for count in row.get(names.count_field, ())]
    if len(counts) != owner_count or sum(counts) != len(found):
        return [()] * owner_count
    ends = list(accumulate(counts))
    return [
        found[end - count : end]
        for end, count in zip(ends, counts, strict=True)
    ]


def _add_bodies(
    row: FieldValues,
    layers: Sequence[str],
    body: ListedBody,
    pdus: Sequence[_Values],
    ends: Sequence[int],
) -> bool:
    """Give each body to its PDU, or return False when that is not clear."""
    values = row.get(body.field, ())
    if not values:
        return True
    if len(ends) == 1:
        pdus[ends[0]][body.field] = values
        return True
    # Each PDU that can have a body must have one, and nothing else.
    bodies = layers[layers.index(body.layer) :]
    if not 1 < len(ends) <= _BODIES_MAX or list(bodies) != [body.layer] * len(
        ends
    ):
        return False
    start = 0
    for number, sub in enumerate(ends, start=1):
        stop = len(values)
        if number < len(ends):
            stop = start + int(row[_build_body_count(body, number)][0])
        if start < stop:
            pdus[sub][body.field] = values[start:stop]
        start = stop
    return True


def _are_single_pdus(
    row: FieldValues, protocols: Sequence[PDUProtocol], request: FieldRequest
) -> bool:
    """Tell whether each protocol in a body has one plain PDU."""
    for index, protocol in enumerate(protocols):
        ciphered = protocol.ciphered
        messages = sum(len(row.get(n, ())) for n in protocol.message_fields)
        if (
            len(row.get(protocol.name, ())) != 1
            or messages > 1
            # It can be inside the PDU before it, and not in the body.
            or (index > 0 and protocol.is_nested)
            or (
                ciphered is not None
                and set(row.get(ciphered.header_field, ()))
                & set(ciphered.values)
            )
            or any(
                name in row and not name.startswith(f"{protocol.name}.")
                for name in request.by_protocol.get(protocol.name, ())
            )
        ):
            return False
    return True
