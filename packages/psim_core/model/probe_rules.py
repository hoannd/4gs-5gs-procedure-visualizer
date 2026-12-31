"""Rules of S1 and S2: what they look for in a trace.

The names of protocols and fields are data in `content/adapters/probe.yaml`,
so no code of the core has them (SAD-PSIM-001, principle N5).
"""

from collections.abc import Iterator, Mapping
from typing import Annotated, Final, Self

from pydantic import Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import Contract, FirstVersion, NonEmptyTuple
from psim_core.model.identifiers import compute_json_rev
from psim_core.model.protocol_adapter import FieldName
from psim_core.model.run_records import RadioSystem

PROBE_RULES_FILE: Final = "adapters/probe.yaml"

NonEmptyText = Annotated[str, Field(min_length=1)]
HexText = Annotated[str, Field(pattern=r"^([0-9a-f]{2})+$")]


class UserPlaneRule(Contract):
    """Packets that S1 leaves out of the merged trace (C.2.2)."""

    # The Decode Manifest has this name as `user_plane_filter`.
    name: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    drop: NonEmptyText


class SignallingProtocol(Contract):
    """A protocol of the report, and the field that each message has once."""

    name: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    count_field: FieldName


class NASRules(Contract):
    """How to find the NAS security contexts of one system (table C3-2)."""

    rat: RadioSystem
    # The signalling protocol that carries the NAS messages. The name of a UE
    # starts with it.
    ue_ref_prefix: NonEmptyText
    # The two IDs of a UE on the signalling connection, network side first.
    ue_id_fields: tuple[FieldName, FieldName]
    header_field: FieldName
    ciphered_headers: NonEmptyTuple[str]
    message_type_field: FieldName
    security_mode_command: str
    key_set_field: FieldName
    # The key set that a UE names in the first message of a connection.
    request_key_set_fields: NonEmptyTuple[FieldName]
    # Each item is one place of the temporary ID of a UE. The fields of an
    # item make the ID together, and all items give the same values.
    temporary_id_fields: NonEmptyTuple[NonEmptyTuple[FieldName]]
    ciphering_field: FieldName
    ciphering_prefix: str
    # Value of the algorithm that leaves the payload in clear text.
    null_ciphering: str
    integrity_field: FieldName
    integrity_prefix: str
    # The bytes of a NAS message, with its security header. A dissector has
    # one field for each kind of place where a message can be.
    pdu_fields: NonEmptyTuple[FieldName]
    # The first bytes of a message whose header says "ciphered", and those
    # that say the opposite (table C3-7), both as hex digits.
    plain_starts: Mapping[HexText, HexText]
    # The first bytes of each message whose header says "ciphered", also of
    # those that S3 cannot change.
    ciphered_starts: NonEmptyTuple[HexText]

    @model_validator(mode="after")
    def _check_plain_starts(self) -> Self:
        for ciphered, plain in self.plain_starts.items():
            if len(ciphered) != len(plain):
                raise PydanticCustomError(
                    "plain_start",
                    "{ciphered} and {plain} have different lengths",
                    {"ciphered": ciphered, "plain": plain},
                )
            if ciphered not in self.ciphered_starts:
                raise PydanticCustomError(
                    "ciphered_start",
                    "{ciphered} is not one of the ciphered starts",
                    {"ciphered": ciphered},
                )
        return self

    def is_ciphered(self, data: bytes) -> bool:
        """Tell whether the header of a message says "ciphered"."""
        return data.startswith(tuple(map(bytes.fromhex, self.ciphered_starts)))

    def build_plain_message(self, data: bytes) -> bytes | None:
        """Return the message with a header that says "not ciphered".

        Returns:
            None when the header is not one that S3 changes.
        """
        for ciphered, plain in self.plain_starts.items():
            start = bytes.fromhex(ciphered)
            if data.startswith(start):
                return bytes.fromhex(plain) + data[len(start) :]
        return None


class TLSVersionRule(Contract):
    """One version of TLS, and the secrets that open it (table C3-8)."""

    value: str
    name: NonEmptyText
    secrets: NonEmptyTuple[NonEmptyText]


class TLSRules(Contract):
    """How to find the TLS connections (table C3-9)."""

    # Interface of the messages in the connections (table C5-6).
    interface: NonEmptyText
    record_field: FieldName
    # A ciphered record of TLS 1.3 has this field. It has the first field too
    # when the decoder opened it.
    protected_field: FieldName
    # Bytes of a record after its header. Each record has one.
    length_field: FieldName
    # Value of a record with data.
    data_record: str
    handshake_field: FieldName
    client_hello: str
    server_hello: str
    random_field: FieldName
    server_name_field: FieldName
    # The first field with a value in a Server Hello has the version.
    version_fields: NonEmptyTuple[FieldName]
    versions: NonEmptyTuple[TLSVersionRule]


class ProbeRules(Contract):
    """The file `content/adapters/probe.yaml`."""

    schema_version: FirstVersion
    user_plane: UserPlaneRule
    preferences: Mapping[str, str]
    # S3 reads the trace with these too. They show the temporary ID that a
    # network gives in a message with a null algorithm.
    decipher_preferences: Mapping[str, str]
    signalling: NonEmptyTuple[SignallingProtocol]
    nas: tuple[NASRules, ...]
    tls: TLSRules

    @model_validator(mode="after")
    def _check_nas_carriers(self) -> Self:
        names = {protocol.name for protocol in self.signalling}
        for nas in self.nas:
            if nas.ue_ref_prefix not in names:
                raise PydanticCustomError(
                    "nas_carrier",
                    "{name} is not a signalling protocol of the rules",
                    {"name": nas.ue_ref_prefix},
                )
        return self

    def list_nas_carriers(self) -> tuple[SignallingProtocol, ...]:
        """Return the protocols that carry the NAS messages."""
        names = {nas.ue_ref_prefix for nas in self.nas}
        return tuple(item for item in self.signalling if item.name in names)

    def compute_rev(self) -> str:
        """Return the hash of the rules. Comments do not change it."""
        return compute_json_rev(self.model_dump(mode="json"))

    def list_null_algorithms(self) -> frozenset[str]:
        """Return the names of the algorithms that cipher nothing."""
        return frozenset(
            f"{nas.ciphering_prefix}{nas.null_ciphering}" for nas in self.nas
        )

    def build_decipher_rules(self) -> Self:
        """Return the rules with which S3 reads the trace."""
        preferences = {**self.preferences, **self.decipher_preferences}
        return self.model_copy(update={"preferences": preferences})

    def list_fields(self) -> tuple[str, ...]:
        """Return each field that S2 reads, once and in a fixed order."""
        return tuple(dict.fromkeys(self._iterate_fields()))

    def _iterate_fields(self) -> Iterator[str]:
        for protocol in self.signalling:
            yield protocol.count_field
        for nas in self.nas:
            yield from nas.ue_id_fields
            yield nas.header_field
            yield nas.message_type_field
            yield nas.key_set_field
            yield from nas.request_key_set_fields
            for names in nas.temporary_id_fields:
                yield from names
            yield nas.ciphering_field
            yield nas.integrity_field
            yield from nas.pdu_fields
        yield self.tls.record_field
        yield self.tls.protected_field
        yield self.tls.length_field
        yield self.tls.handshake_field
        yield self.tls.random_field
        yield self.tls.server_name_field
        yield from self.tls.version_fields
