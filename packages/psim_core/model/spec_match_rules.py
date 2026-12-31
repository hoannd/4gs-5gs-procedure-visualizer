"""Rules of S8: which node of a message is which IE of the spec (D.5.7).

The names of protocols and fields are data in `content/`, so no code of the
core has them. The file is not in `content/adapters/`, because the result of
S4 does not depend on it and `adapter_rev` must not change with it.
"""

from collections.abc import Mapping
from typing import Annotated, Final, Literal

from pydantic import Field

from psim_core.model.contract import (
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.protocol_adapter import FieldName

SPEC_MATCH_RULES_FILE: Final = "spec-catalog/match-rules.yaml"

_Code = Annotated[int, Field(ge=0)]


class CodePart(Contract):
    """A number in the message that is also in the attributes of the IE."""

    attr: Literal["ie_id", "ie_type", "instance", "avp_code", "vendor_id"]
    field: FieldName
    # Bits of the field that hold the number, when it shares its bytes.
    mask: Omittable[Annotated[int, Field(ge=1)]] = None
    # Numbers that all stand for one IE.
    same: tuple[NonEmptyTuple[_Code], ...] = ()

    def normalize(self, code: int) -> int:
        """Return one number for all numbers that stand for the same IE."""
        return next((group[0] for group in self.same if code in group), code)


class CodeMatching(Contract):
    """The message has the code of each IE. A part of an IE can lack one."""

    method: Literal["code"]
    code: NonEmptyTuple[CodePart]
    # The node with the content, inside the node that has the code. Without
    # it, the node that has the code is the IE.
    value_fields: tuple[FieldName, ...] = ()
    # The dissector names a part of an IE after the spec, with this in front.
    name_prefix: Omittable[Annotated[str, Field(min_length=1)]] = None


class OctetMatching(Contract):
    """Mandatory IEs have a fixed order, and the others start with an IEI."""

    method: Literal["octets"]
    # `type` of the IE with the message type, and the fields that show it.
    message_type: Annotated[str, Field(min_length=1)]
    message_type_fields: NonEmptyTuple[FieldName]
    # Bits without a meaning, which can stand beside an IE in its octet.
    spare_fields: tuple[FieldName, ...] = ()


class JSONMatching(Contract):
    """The IEs are the members of a JSON object."""

    method: Literal["json"]
    member_field: FieldName
    key_field: FieldName
    # Nodes around other members or values.
    group_fields: NonEmptyTuple[FieldName]
    # A part of a multipart body, and the header with its content type.
    part_field: FieldName
    part_type_field: FieldName


MatchingRule = Annotated[
    CodeMatching | OctetMatching | JSONMatching, Field(discriminator="method")
]


class SpecMatchRules(Contract):
    """The file `content/spec-catalog/match-rules.yaml`."""

    schema_version: FirstVersion
    # By the `protocol` of the Spec Entry.
    protocols: Mapping[str, MatchingRule]

    def list_fields(self) -> tuple[str, ...]:
        """Return the names of all fields, for the check of tshark."""
        return tuple(
            field
            for rule in self.protocols.values()
            for field in _list_rule_fields(rule)
        )


def _list_rule_fields(rule: MatchingRule) -> tuple[FieldName, ...]:
    match rule:
        case CodeMatching():
            return (*(part.field for part in rule.code), *rule.value_fields)
        case OctetMatching():
            return (*rule.message_type_fields, *rule.spare_fields)
        case JSONMatching():
            return (
                rule.member_field,
                rule.key_field,
                *rule.group_fields,
                rule.part_field,
                rule.part_type_field,
            )
