"""The fields of the layers that carry a PDU (SAD C.4.3)."""

from decimal import Decimal
from typing import Final

from psim_core.decoding.message_ends import PDUCarrier
from psim_core.decoding.raw_pdu import FieldValues
from psim_core.model.message_record import Transport

# tshark numbers the TCP connections of a file from 0.
CONNECTION_FIELD: Final = "tcp.stream"
_TIME: Final = "frame.time_epoch"
_INTERFACE: Final = "frame.interface_id"
_LENGTH: Final = "frame.len"
_CAPTURED_LENGTH: Final = "frame.cap_len"
_TRANSPORTS: Final = (Transport.SCTP, Transport.UDP, Transport.TCP)
_RETRANSMISSIONS: Final = (
    "sctp.retransmission",
    "tcp.analysis.retransmission",
)
PORT_FIELDS: Final = tuple(f"{name}.srcport" for name in _TRANSPORTS)
CARRIER_FIELDS: Final = (
    _TIME,
    _INTERFACE,
    _LENGTH,
    _CAPTURED_LENGTH,
    "ip.src",
    "ip.dst",
    "ipv6.src",
    "ipv6.dst",
    *PORT_FIELDS,
    *(f"{name}.dstport" for name in _TRANSPORTS),
    CONNECTION_FIELD,
    *_RETRANSMISSIONS,
)


def read_carrier(values: FieldValues) -> PDUCarrier:
    """Give the fields of the lower layers the names of the domain model."""

    def get(name: str) -> str | None:
        return values.get(name, (None,))[0]

    def get_number(name: str) -> int | None:
        text = get(name)
        return None if text is None else int(text, 0)

    transport = next(
        (name for name in _TRANSPORTS if f"{name}.srcport" in values),
        Transport.NONE,
    )
    length, captured = get_number(_LENGTH), get_number(_CAPTURED_LENGTH)
    return PDUCarrier(
        ts=int(Decimal(get(_TIME) or "0").scaleb(9)),
        capture_point=get_number(_INTERFACE),
        src_ip=get("ip.src") or get("ipv6.src"),
        dst_ip=get("ip.dst") or get("ipv6.dst"),
        src_port=get_number(f"{transport}.srcport"),
        dst_port=get_number(f"{transport}.dstport"),
        transport=transport,
        is_truncated=(
            length is not None and captured is not None and captured < length
        ),
        is_retransmission=any(name in values for name in _RETRANSMISSIONS),
    )
