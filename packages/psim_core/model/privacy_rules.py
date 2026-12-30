"""Which values of a trace the privacy filter changes (SAD C.9.2).

The names of fields and members are data in `content/adapters/privacy.yaml`,
so no code of the core has them (SAD-PSIM-001, principle N5). The decisions
are in ADR-PSIM-054.
"""

import re
from collections import Counter
from collections.abc import Iterator, Mapping
from enum import StrEnum
from ipaddress import IPv4Network, IPv6Network, ip_network
from typing import Annotated, Final, Self

from pydantic import AfterValidator, Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import (
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.protocol_adapter import FieldName

PRIVACY_RULES_FILE: Final = "adapters/privacy.yaml"

_IPV4: Final = 4


class ValueKind(StrEnum):
    """What a value says, and so what the privacy filter does with it."""

    # The filter puts a false value of the same form in the place of these.
    SUBSCRIBER = "subscriber"
    CONCEALED_SUBSCRIBER = "concealed_subscriber"
    PHONE_NUMBER = "phone_number"
    DEVICE = "device"
    TEMPORARY_ID = "temporary_id"
    # Of a cell or of a station: the ID of a station starts that of its cells.
    CELL = "cell"
    UE_ADDRESS = "ue_address"
    NODE_ADDRESS = "node_address"
    # The name from the Topology Map takes the place of this one.
    NODE_NAME = "node_name"
    # A longer text with one of the values above in it, such as a path.
    COMPOSITE = "composite"
    # A number that the network calculates from an identifier. It becomes a
    # fixed pattern.
    DERIVED = "derived"
    ABSOLUTE_TIME = "absolute_time"
    # Secret in each profile, also in `raw`.
    KEY = "key"
    # What people send to each other. It leaves each pack, also a `raw` one.
    CONTENT = "content"


REMOVED_KINDS: Final = frozenset({ValueKind.KEY, ValueKind.CONTENT})


def _check_network(text: str) -> str:
    try:
        ip_network(text)
    except ValueError as err:
        raise PydanticCustomError(
            "address_range", "not a range of IP addresses"
        ) from err
    return text


AddressRange = Annotated[str, AfterValidator(_check_network)]
# The name of a member of a JSON body. With the names around it, it is only
# this member in these places. The index of a list is not a name.
MemberName = Annotated[
    str, Field(pattern=r"^[A-Za-z0-9_-]+(/[A-Za-z0-9_-]+)*$")
]
IdentifierName = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*$")]


class AddressRanges(Contract):
    """Where the false addresses of one kind come from."""

    ipv4: AddressRange
    ipv6: AddressRange

    @property
    def ipv4_network(self) -> IPv4Network:
        """The range for addresses of version 4."""
        return IPv4Network(self.ipv4)

    @property
    def ipv6_network(self) -> IPv6Network:
        """The range for addresses of version 6."""
        return IPv6Network(self.ipv6)

    def get_network(self, version: int) -> IPv4Network | IPv6Network:
        """Return the range for the addresses of a version of IP."""
        return self.ipv4_network if version == _IPV4 else self.ipv6_network

    @model_validator(mode="after")
    def _check_versions(self) -> Self:
        versions = [ip_network(item).version for item in (self.ipv4, self.ipv6)]
        if versions != [4, 6]:
            raise PydanticCustomError(
                "address_range", "a range has the wrong version of IP"
            )
        return self


class FalseAddresses(Contract):
    """The ranges of the UEs and of the nodes. They have no common part."""

    ue: AddressRanges
    node: AddressRanges

    @model_validator(mode="after")
    def _check_overlap(self) -> Self:
        if self.ue.ipv4_network.overlaps(
            self.node.ipv4_network
        ) or self.ue.ipv6_network.overlaps(self.node.ipv6_network):
            raise PydanticCustomError(
                "address_range", "the UEs and the nodes share addresses"
            )
        return self


class NetworkFields(Contract):
    """Fields with a network code. They show how long its second part is."""

    country: FieldName
    network: FieldName


class FieldChoice(Contract):
    """A field whose kind is in another field of the same group."""

    field: FieldName
    by: FieldName
    kinds: Annotated[Mapping[str, ValueKind], Field(min_length=1)]


class TextDigits(StrEnum):
    """How a text writes a number."""

    DECIMAL = "decimal"
    HEXADECIMAL = "hexadecimal"


def _check_pattern(text: str) -> str:
    try:
        groups = re.compile(text).groupindex.keys()
    except re.error as err:
        raise PydanticCustomError("text_form", "not a pattern") from err
    if groups not in ({"value"}, {"value", "country", "network"}):
        raise PydanticCustomError("text_form", "a pattern has wrong groups")
    return text


class TextForm(Contract):
    """How a value looks inside a longer text."""

    kind: ValueKind
    # The group `value` changes. The others are the PLMN of an MSIN.
    pattern: Annotated[str, AfterValidator(_check_pattern)]
    digits: TextDigits = TextDigits.DECIMAL
    # The length of the ID of a cell or a station.
    bits: Omittable[int] = None


class IdentifierKinds(Contract):
    """What the identifiers of the protocol adapters are."""

    masked: Mapping[ValueKind, NonEmptyTuple[IdentifierName]]
    # An identifier with a role, such as the type of a subscription.
    by_role: Mapping[IdentifierName, Mapping[str, ValueKind]] = Field(
        default_factory=dict
    )
    kept: tuple[IdentifierName, ...]

    def list_names(self) -> tuple[str, ...]:
        """Return each identifier that the catalogue knows."""
        return tuple(self._iterate_names())

    @model_validator(mode="after")
    def _check_names(self) -> Self:
        _refuse_repeated(self._iterate_names())
        return self

    def _iterate_names(self) -> Iterator[str]:
        for names in self.masked.values():
            yield from names
        yield from self.by_role
        yield from self.kept


class PrivacyRules(Contract):
    """The file `content/adapters/privacy.yaml`."""

    schema_version: FirstVersion
    false_addresses: FalseAddresses
    # The country codes with one or two digits. All others have three.
    short_country_codes: NonEmptyTuple[
        Annotated[str, Field(pattern=r"^[1-9][0-9]?$")]
    ]
    networks: NonEmptyTuple[NetworkFields]
    # Fields with an MSIN. The PLMN is in the fields beside them.
    without_network: tuple[FieldName, ...] = ()
    # The length of an ID that has spare bits before it.
    bit_lengths: Mapping[FieldName, int] = Field(default_factory=dict)
    # Generated fields with the path and the value of a member in the label.
    member_paths: tuple[FieldName, ...] = ()
    # From a member to the one beside it that has its number of bits.
    member_bit_lengths: Mapping[MemberName, MemberName] = Field(
        default_factory=dict
    )
    texts: tuple[TextForm, ...] = ()
    fields: Mapping[ValueKind, NonEmptyTuple[FieldName]]
    choices: tuple[FieldChoice, ...] = ()
    members: Mapping[ValueKind, NonEmptyTuple[MemberName]]
    identifiers: IdentifierKinds

    @model_validator(mode="after")
    def _check_names(self) -> Self:
        _refuse_repeated(
            [
                *(name for names in self.fields.values() for name in names),
                *(choice.field for choice in self.choices),
            ]
        )
        _refuse_repeated(
            name for names in self.members.values() for name in names
        )
        _refuse_repeated(self.short_country_codes)
        return self

    def list_fields(self) -> tuple[str, ...]:
        """Return each field of the catalogue, once and in a fixed order."""
        return tuple(dict.fromkeys(self._iterate_fields()))

    def find_field_kind(self, name: str) -> ValueKind | None:
        """Return the kind of a field, without the fields with a choice."""
        for kind, names in self.fields.items():
            if name in names:
                return kind
        return None

    def find_member_kind(self, path: str) -> ValueKind | None:
        """Return the kind of a member of a JSON body.

        The rule with the most names around the member counts.

        Args:
            path: The names from the top of the body, with `/` between them.
        """
        parts = [
            part
            for part in path.split("/")
            if part and part != "[]" and not part.isdecimal()
        ]
        kinds = {
            name: kind for kind, names in self.members.items() for name in names
        }
        for start in range(len(parts)):
            kind = kinds.get("/".join(parts[start:]))
            if kind is not None:
                return kind
        return None

    def _iterate_fields(self) -> Iterator[str]:
        for network in self.networks:
            yield network.country
            yield network.network
        yield from self.without_network
        yield from self.bit_lengths
        yield from self.member_paths
        for names in self.fields.values():
            yield from names
        for choice in self.choices:
            yield choice.field
            yield choice.by


def _refuse_repeated(
    names: Iterator[str] | list[str] | tuple[str, ...],
) -> None:
    repeated = [name for name, count in Counter(names).items() if count > 1]
    if repeated:
        raise PydanticCustomError(
            "repeated_name",
            "{names} is there twice",
            {"names": ", ".join(repeated)},
        )
