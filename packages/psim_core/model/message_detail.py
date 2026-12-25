"""Message Detail: all data of the popup of one message (Z.2.5)."""

from enum import StrEnum
from typing import Annotated

from pydantic import ConfigDict, Field

from psim_core.model.contract import (
    Base64Data,
    Contract,
    Count,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.identifiers import MessageKey
from psim_core.model.vocabulary import (
    CipherState,
    DecodeQuality,
    PrivacyProfile,
)


class DataSourceKind(StrEnum):
    """Origin of a block of bytes in the tab Hex."""

    FRAME = "frame"
    REASSEMBLED = "reassembled"
    DECRYPTED = "decrypted"
    DECIPHERED = "deciphered"
    ORIGINAL = "original"


class NodeKind(StrEnum):
    """Kind of a node in the tree of IEs (table Z2-2)."""

    PROTO = "proto"
    FIELD = "field"
    GENERATED = "generated"
    EXPERT = "expert"


class NodeQuality(StrEnum):
    """Whether the dissector understood a node."""

    OK = "ok"
    MALFORMED = "malformed"
    UNKNOWN = "unknown"
    CIPHERED = "ciphered"


class FrameInfo(Contract):
    """Facts about the frame that carried the message."""

    number: int
    ts: int
    len: int
    cap_len: int
    capture_point: str | None = None


class MessageSummary(Contract):
    """Head line of the popup."""

    protocol: str
    msg_type: str
    msg_name: str
    interface: str | None = None
    src_node: str | None = None
    dst_node: str | None = None
    src: str | None = None
    dst: str | None = None


class DataSource(Contract):
    """One block of bytes."""

    id: Count
    name: str
    kind: Omittable[DataSourceKind] = None
    length: Count
    data: Annotated[Base64Data, Field(alias="bytes")]


class PDURange(Contract):
    """Place of the PDU in a data source."""

    source: int
    offset: int
    length: int


class MaskedRange(Contract):
    """Bytes that the privacy filter replaced."""

    model_config = ConfigDict(extra="allow")

    source: int
    offset: int
    length: int


class DetailNode(Contract):
    """One node in the tree of IEs."""

    label: str
    field: str | None = None
    kind: Omittable[NodeKind] = None
    source: Omittable[Count] = None
    offset: Omittable[Count] = None
    length: Omittable[Count] = None
    quality: Omittable[NodeQuality] = None
    spec_ie: str | None = None
    masked: Omittable[bool] = None
    children: Omittable[tuple[DetailNode, ...]] = None


class PrivacyMark(Contract):
    """Privacy profile of the file and the bytes that it changed."""

    profile: PrivacyProfile
    masked: tuple[MaskedRange, ...] = ()


class MessageDetail(Contract):
    """The file `messages/<frame>.<sub>.json`."""

    schema_version: FirstVersion
    key: MessageKey
    parent: str | None = None
    frame: FrameInfo
    summary: MessageSummary
    cipher_state: CipherState
    cipher_note: str | None = None
    decode_quality: DecodeQuality
    flags: tuple[str, ...] = ()
    sources: NonEmptyTuple[DataSource]
    pdu: PDURange
    carrier: tuple[DetailNode, ...] = ()
    tree: tuple[DetailNode, ...]
    privacy: Omittable[PrivacyMark] = None
