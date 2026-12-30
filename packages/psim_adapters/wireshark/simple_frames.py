"""Find the PDUs of a frame from its list of fields (SAD C.4.5).

A frame with one PDU in each layer needs only the values that `tshark -T
fields` writes. The module `listed_frames` divides the values of some other
frames. The rest needs the tree, which costs much more to read.
"""

from typing import Final

from psim_adapters.wireshark.listed_frames import (
    NUMBER_FIELD,
    build_length_field,
    list_helper_fields,
    read_length,
    read_listed_frame,
)
from psim_core.decoding.dissection_tree import explain_ciphered
from psim_core.decoding.raw_pdu import FieldRequest, FieldValues, RawPDU
from psim_core.model.dissection_rules import DissectionRules, PDUProtocol
from psim_core.model.frame_lists import FrameLists
from psim_core.model.nas_notes import NO_NOTES, FrameNotes
from psim_core.model.vocabulary import DecodeQuality

MALFORMED_FIELD: Final = "_ws.malformed"
EXPERT_FIELD: Final = "_ws.expert"
SEVERITY_FIELD: Final = "_ws.expert.severity"
GROUP_FIELD: Final = "_ws.expert.group"
# The numbers that tshark writes for the severity "Error" and for the group
# "Undecoded" of a remark.
ERROR_SEVERITY: Final = str(0x00800000)
UNDECODED_GROUP: Final = str(0x05000000)
_LAYERS_FIELD: Final = "frame.protocols"
_LAYER_SEPARATOR: Final = ":"
# A protocol inside another one makes two PDUs. With three, the names of the
# layers do not show which one is inside which.
_SIMPLE_PDU_LIMIT: Final = 2


def list_fields(
    rules: DissectionRules, request: FieldRequest, frame_lists: FrameLists
) -> tuple[str, ...]:
    """Return all fields to read, with those that the rules need."""
    names = [NUMBER_FIELD, _LAYERS_FIELD, MALFORMED_FIELD]
    names += [SEVERITY_FIELD, GROUP_FIELD, *request.carrier]
    for protocol in rules.protocols:
        names += protocol.list_fields()
        names += request.by_protocol.get(protocol.name, ())
    names += [build_length_field(protocol) for protocol in rules.protocols]
    names += list_helper_fields(rules, frame_lists)
    return tuple(dict.fromkeys(names))


def read_simple_frame(
    row: FieldValues,
    rules: DissectionRules,
    request: FieldRequest,
    frame_lists: FrameLists,
    notes: FrameNotes = NO_NOTES,
) -> tuple[RawPDU, ...] | None:
    """Return the PDUs of a frame, or None when they need its tree.

    Args:
        row: The values of all fields of `list_fields`.
        rules: The protocols that have PDUs.
        request: The fields that the caller wants.
        frame_lists: The rules to divide the values of a frame.
        notes: What S3 knows about the ciphered parts of the frame.
    """
    layers = _list_layers(row)
    protocols = [
        protocol
        for name in dict.fromkeys(layers)
        if (protocol := rules.find_protocol(name)) is not None
        and (protocol.required_field is None or protocol.required_field in row)
    ]
    if not protocols:
        return ()
    if (
        MALFORMED_FIELD in row
        # The remark can belong to any layer. Only the tree shows which one.
        or ERROR_SEVERITY in row.get(SEVERITY_FIELD, ())
        or _repeats_carrier(layers, protocols[0].name)
        # The same is true for an element that the dissector does not know.
        or any(_has_unknown_element(row, p) for p in protocols)
    ):
        return None
    undecoded_count = row.get(GROUP_FIELD, ()).count(UNDECODED_GROUP)
    if (
        undecoded_count
        or _has_unclear_order(protocols)
        or any(_can_repeat(row, layers, protocol) for protocol in protocols)
        or _shares_fields(row, protocols, request)
    ):
        lists = frame_lists.find_protocol(protocols[0].name)
        if lists is None:
            return None
        return read_listed_frame(
            row,
            layers,
            protocols,
            request,
            lists,
            undecoded_count=undecoded_count,
        )
    number = int(row[NUMBER_FIELD][0])
    return tuple(
        RawPDU(
            frame=number,
            sub=sub,
            parent_sub=sub - 1 if sub else None,
            protocol=protocol.name,
            is_ciphered=(is_ciphered := _has_ciphered_header(row, protocol)),
            is_malformed=False,
            decode_quality=DecodeQuality.FULL,
            carrier=_select(row, request.carrier),
            fields=_select_fields(row, protocol, request),
            length=read_length(row, protocol),
            # All PDUs of a simple frame are in one signalling message.
            cipher_reason=(
                explain_ciphered(notes.find_reason(0)) if is_ciphered else None
            ),
        )
        for sub, protocol in enumerate(protocols)
    )


def has_layer(row: FieldValues, name: str) -> bool:
    """Tell whether a frame has a layer of the protocol."""
    return name in _list_layers(row)


def _list_layers(row: FieldValues) -> list[str]:
    return row.get(_LAYERS_FIELD, ("",))[0].split(_LAYER_SEPARATOR)


def _has_unclear_order(protocols: list[PDUProtocol]) -> bool:
    return len(protocols) > _SIMPLE_PDU_LIMIT or any(
        not protocol.is_nested for protocol in protocols[1:]
    )


def _repeats_carrier(layers: list[str], first_pdu: str) -> bool:
    """Tell whether a layer below the PDU occurs twice, as in a tunnel."""
    carrier = layers[: layers.index(first_pdu)]
    return len(set(carrier)) != len(carrier)


def _can_repeat(
    row: FieldValues, layers: list[str], protocol: PDUProtocol
) -> bool:
    """Tell whether the frame can have two PDUs of the protocol."""
    layer_count = layers.count(protocol.name)
    if _drops_content(row, protocol):
        # What follows the first header is a guess, and it is dropped. So one
        # layer is one PDU, with any number of messages in the guess.
        return layer_count > 1
    messages = sum(len(row.get(name, ())) for name in protocol.message_fields)
    if messages > 1:
        return True
    ciphered = protocol.ciphered
    if (
        ciphered is not None
        and ciphered.guards_inner_layer
        and len(row.get(build_length_field(protocol), ())) > 1
    ):
        # A container has no message type when its content is ciphered.
        return True
    if (
        ciphered is not None
        and ciphered.drop_content
        and set(row.get(ciphered.header_field, ())) & set(ciphered.values)
    ):
        return True
    if protocol.repeats_layer and messages == 1:
        # One PDU gives the name once or twice.
        return layer_count > 2  # noqa: PLR2004 - as the comment says
    return layer_count > 1


def _shares_fields(
    row: FieldValues, protocols: list[PDUProtocol], request: FieldRequest
) -> bool:
    """Tell whether a value can belong to either of two PDUs."""
    return len(protocols) > 1 and any(
        name in row and not name.startswith(f"{protocol.name}.")
        for protocol in protocols
        for name in request.by_protocol.get(protocol.name, ())
    )


def _has_ciphered_header(row: FieldValues, protocol: PDUProtocol) -> bool:
    if protocol.ciphered is None:
        return False
    headers = row.get(protocol.ciphered.header_field, ())
    return bool(headers) and headers[0] in protocol.ciphered.values


def _has_unknown_element(row: FieldValues, protocol: PDUProtocol) -> bool:
    return (
        protocol.unknown is not None
        # The content is then a guess, and it is dropped.
        and not _drops_content(row, protocol)
        and protocol.unknown.are_in(lambda name: row.get(name, ()))
    )


def _drops_content(row: FieldValues, protocol: PDUProtocol) -> bool:
    return (
        protocol.ciphered is not None
        and protocol.ciphered.drop_content
        and _has_ciphered_header(row, protocol)
    )


def _select_fields(
    row: FieldValues, protocol: PDUProtocol, request: FieldRequest
) -> FieldValues:
    if protocol.ciphered is not None and _drops_content(row, protocol):
        # The first header is the only value that is not a guess.
        header = protocol.ciphered.header_field
        row = {header: row[header][:1]}
    return _select(row, request.by_protocol.get(protocol.name, ()))


def _select(row: FieldValues, names: tuple[str, ...]) -> FieldValues:
    return {name: row[name] for name in names if name in row}
