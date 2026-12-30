"""Message Record: one line of the Message Index (Z.2.3)."""

from collections.abc import Mapping
from enum import StrEnum
from typing import Annotated

from pydantic import Field

from psim_core.model.contract import Contract, Count, Omittable, UniqueTuple
from psim_core.model.identifiers import MessageKey, format_message_key
from psim_core.model.nas_notes import CipheredReason
from psim_core.model.vocabulary import (
    CipherState,
    DecodeQuality,
    MessageKind,
)


class Transport(StrEnum):
    """Transport layer that carried a message."""

    SCTP = "sctp"
    UDP = "udp"
    TCP = "tcp"
    NONE = "none"


class CauseClass(StrEnum):
    """Meaning of the cause for the transaction."""

    ACCEPT = "accept"
    REJECT = "reject"


class MessageFlag(StrEnum):
    """Remark on the quality of one record."""

    MALFORMED = "malformed"
    TRUNCATED = "truncated"
    UNREASSEMBLED = "unreassembled"
    RETRANS = "retrans"
    HPACK_MISSING = "hpack_missing"
    MULTI_UE = "multi_ue"
    UNKNOWN_IE = "unknown_ie"


class MessageIdentifier(Contract):
    """One identifier of a UE, a session or a node in a message."""

    kind: str
    value: str
    role: str | None = None
    scope: str | None = None


class MessageRecord(Contract):
    """One PDU in normal form. It has no tree of IEs."""

    frame: Annotated[int, Field(ge=1)]
    sub: Count
    parent_sub: Count | None = None
    # Set only when the message around this one is in another frame.
    parent_frame: Omittable[Annotated[int, Field(ge=1)]] = None
    ts: Annotated[int, Field(description="Nanoseconds since the epoch")]
    capture_point: Omittable[Count] = None
    src_ip: str | None = None
    dst_ip: str | None = None
    src_port: int | None = None
    dst_port: int | None = None
    transport: Transport
    conn_id: str | None = None
    src_node: str | None = None
    dst_node: str | None = None
    interface: str | None = None
    protocol: str
    msg_type: str
    msg_name: Omittable[str] = None
    msg_code: str | None = None
    kind: MessageKind
    ids: tuple[MessageIdentifier, ...] = ()
    txn: str | None = None
    cause: str | None = None
    cause_class: CauseClass | None = None
    attrs: Mapping[str, str] = Field(default_factory=dict)
    cipher_state: CipherState
    # Set only when nobody can read the message.
    cipher_reason: Omittable[CipheredReason] = None
    decode_quality: DecodeQuality
    flags: UniqueTuple[MessageFlag] = ()
    dup_of: MessageKey | None = None
    retrans_of: MessageKey | None = None
    # The PDU with the joined body, when it is not the PDU of the key.
    body_frame: int | None = None
    body_sub: Omittable[Count] = None
    len: Omittable[Count] = None

    @property
    def key(self) -> str:
        """Message key, such as `1532.0`."""
        return format_message_key(self.frame, self.sub)

    @property
    def parent_key(self) -> str | None:
        """Message key of the message around this one."""
        if self.parent_sub is None:
            return None
        return format_message_key(
            self.parent_frame or self.frame, self.parent_sub
        )

    def meets(self, where: Mapping[str, str]) -> bool:
        """Tell whether the record has each of the given values.

        Args:
            where: Values by their name in the content: `cause`,
                `cause_class`, `kind`, or `attrs.<name>`.
        """
        return all(
            self._read_value(name) == value for name, value in where.items()
        )

    def _read_value(self, name: str) -> str | None:
        group, dot, key = name.partition(".")
        if dot and group == "attrs":
            return self.attrs.get(key)
        values = {
            "cause": self.cause,
            "cause_class": self.cause_class,
            "kind": self.kind,
        }
        return values.get(name)
