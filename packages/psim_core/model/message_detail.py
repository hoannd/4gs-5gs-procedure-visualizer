"""Message Detail: all data of the popup of one message (Z.2.5)."""

from collections.abc import Iterable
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


class TextFormat(StrEnum):
    """Format of a body that people read as text."""

    JSON = "json"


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


class FragmentPlace(Contract):
    """Where the bytes of a fragment are in another data source."""

    source: Count
    offset: Count


class SourceFragment(Contract):
    """A part of a joined data source, and the frame that carried it."""

    frame: Count
    offset: Count
    length: Count
    # Only the fragment in the frame of the message has a place.
    place: Omittable[FragmentPlace] = None


class DataSource(Contract):
    """One block of bytes."""

    id: Count
    name: str
    kind: Omittable[DataSourceKind] = None
    length: Count
    data: Annotated[Base64Data, Field(alias="bytes")]
    fragments: Omittable[NonEmptyTuple[SourceFragment]] = None
    # What S3 did to the frame. It names the context and never a key.
    note: Omittable[str] = None


class PDURange(Contract):
    """Place of the PDU in a data source."""

    source: int
    offset: int
    length: int


class TextBody(Contract):
    """Place of a body that people read as text."""

    source: Count
    offset: Count
    length: Count
    format: TextFormat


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
    bodies: Omittable[NonEmptyTuple[TextBody]] = None
    privacy: Omittable[PrivacyMark] = None


def pair_originals(sources: Iterable[DataSource]) -> dict[int, int]:
    """Return the block that S3 changed for each block of original bytes.

    The two have the same length, and the changed one comes first.
    """
    pairs = {}
    changed = None
    for source in sources:
        if source.kind is DataSourceKind.DECIPHERED:
            changed = source.id
        elif source.kind is DataSourceKind.ORIGINAL and changed is not None:
            pairs[source.id] = changed
    return pairs
