"""The fields of each PDU, before an adapter gives them a meaning (C.4.3)."""

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field

from psim_core.decoding.dissection_tree import SplitPDU
from psim_core.model.nas_notes import CipheredReason
from psim_core.model.vocabulary import DecodeQuality

type FieldValues = Mapping[str, tuple[str, ...]]


@dataclass(frozen=True, slots=True)
class FieldRequest:
    """The fields that the caller wants."""

    # Fields of the layers that carry a PDU, such as an address or a port.
    carrier: tuple[str, ...] = ()
    # Fields of the PDUs, by the name of the protocol.
    by_protocol: Mapping[str, tuple[str, ...]] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class RawPDU:
    """One PDU with the fields that the caller asked for."""

    frame: int
    sub: int
    parent_sub: int | None
    protocol: str
    is_ciphered: bool
    is_malformed: bool
    decode_quality: DecodeQuality
    # A field without a value is absent. A dissector can give a value twice.
    carrier: FieldValues
    fields: FieldValues
    # Bytes of the PDU, with the PDUs inside it.
    length: int | None = None
    has_unknown_element: bool = False
    # Set only for a ciphered PDU.
    cipher_reason: CipheredReason | None = None


def build_raw_pdu(frame: int, pdu: SplitPDU, request: FieldRequest) -> RawPDU:
    """Take the fields of a PDU from the tree of its frame."""
    names = request.by_protocol.get(pdu.protocol, ())
    return RawPDU(
        frame=frame,
        sub=pdu.sub,
        parent_sub=pdu.parent_sub,
        protocol=pdu.protocol,
        is_ciphered=pdu.is_ciphered,
        is_malformed=pdu.is_malformed,
        decode_quality=pdu.decode_quality,
        carrier=dict(_iterate_values(request.carrier, pdu.list_carrier_values)),
        fields=dict(_iterate_values(names, pdu.list_values)),
        length=pdu.root.length,
        has_unknown_element=pdu.has_unknown_element,
        cipher_reason=pdu.cipher_reason,
    )


def _iterate_values(
    names: tuple[str, ...], read: Callable[[str], tuple[str, ...]]
) -> Iterator[tuple[str, tuple[str, ...]]]:
    for name in names:
        values = read(name)
        if values:
            yield name, values
