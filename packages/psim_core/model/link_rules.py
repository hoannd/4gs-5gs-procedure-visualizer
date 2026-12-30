"""Link rules: when two identifiers belong to the same UE (Z.2.7)."""

from enum import StrEnum
from typing import Annotated, Any, Final, Self

from pydantic import ConfigDict, Field, RootModel, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import Contract, NonEmptyTuple, Omittable
from psim_core.model.identifiers import MessageType


class LinkRuleKind(StrEnum):
    """Kinds of rules (table C6-3), and those about the life of a value.

    `expire` and `replace` end a value, and `assign` starts a new one.
    """

    SAME_MESSAGE = "same_message"
    REQUEST_RESPONSE = "request_response"
    ADDRESSED = "addressed"
    SHARED_VALUE = "shared_value"
    ADJACENT = "adjacent"
    EXPIRE = "expire"
    REPLACE = "replace"
    ASSIGN = "assign"


class LinkMatch(StrEnum):
    """Part of an identifier that must be equal on both sides."""

    VALUE = "value"
    ADDRESS = "address"
    SCOPE = "scope"


class LinkStrength(StrEnum):
    """A weak link never joins two UE Contexts."""

    STRONG = "strong"
    WEAK = "weak"


class LinkSide(Contract):
    """One side of a rule that compares two protocols."""

    adapter: str
    id: str
    role: Omittable[str] = None
    in_: Annotated[Omittable[NonEmptyTuple[MessageType]], Field(alias="in")] = (
        None
    )


_FIELDS_BY_VALUE: Final = ("adapters", "ids", "strength")
_REQUIRED_FIELDS: Final[dict[LinkRuleKind, tuple[str, ...]]] = {
    LinkRuleKind.SAME_MESSAGE: _FIELDS_BY_VALUE,
    LinkRuleKind.REQUEST_RESPONSE: _FIELDS_BY_VALUE,
    LinkRuleKind.ADDRESSED: _FIELDS_BY_VALUE,
    LinkRuleKind.SHARED_VALUE: ("left", "right", "match", "strength"),
    LinkRuleKind.ADJACENT: ("adapters", "within", "strength"),
    LinkRuleKind.EXPIRE: ("on", "expire"),
    LinkRuleKind.REPLACE: ("on", "id"),
    LinkRuleKind.ASSIGN: ("on", "id"),
}
_KINDS_BY_FIELD: Final[dict[str, tuple[LinkRuleKind, ...]]] = {
    "roles": (
        LinkRuleKind.ADDRESSED,
        LinkRuleKind.EXPIRE,
        LinkRuleKind.ASSIGN,
    ),
    "after": (LinkRuleKind.EXPIRE, LinkRuleKind.REPLACE),
}
_DURATION: Final = r"^[0-9]+(ms|s|m|h)$"


def _describe_kind(kind: LinkRuleKind) -> dict[str, Any]:
    rule: dict[str, Any] = {"required": list(_REQUIRED_FIELDS[kind])}
    if kind is LinkRuleKind.ADJACENT:
        rule["properties"] = {"strength": {"const": LinkStrength.WEAK.value}}
    return {
        "if": {"properties": {"kind": {"const": kind.value}}},
        "then": rule,
    }


class LinkRule(Contract):
    """One rule. Its kind decides which fields it needs."""

    model_config = ConfigDict(
        json_schema_extra={
            "allOf": [_describe_kind(kind) for kind in LinkRuleKind]
        }
    )

    rule: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    kind: LinkRuleKind
    adapters: Omittable[NonEmptyTuple[str]] = None
    ids: Omittable[NonEmptyTuple[str]] = None
    # Only the identifiers with one of these roles. A rule of kind
    # `addressed` reads an identifier with no role too.
    roles: Omittable[NonEmptyTuple[str]] = None
    left: Omittable[LinkSide] = None
    right: Omittable[LinkSide] = None
    match: Omittable[NonEmptyTuple[LinkMatch]] = None
    on: Omittable[MessageType | NonEmptyTuple[MessageType]] = None
    expire: Omittable[NonEmptyTuple[str]] = None
    id: Omittable[str] = None
    within: Omittable[Annotated[str, Field(pattern=_DURATION)]] = None
    # The value stays valid for this time after the message that ends it.
    after: Omittable[Annotated[str, Field(pattern=_DURATION)]] = None
    strength: Omittable[LinkStrength] = None
    # The value names one subscriber, so two values are two subscribers.
    permanent: Omittable[bool] = None

    @model_validator(mode="after")
    def _check_kind(self) -> Self:
        for name in _REQUIRED_FIELDS[self.kind]:
            if getattr(self, name) is None:
                raise PydanticCustomError(
                    "link_rule",
                    "a rule of this kind needs the field {field}",
                    {"field": name},
                )
        if (
            self.kind is LinkRuleKind.ADJACENT
            and self.strength is not LinkStrength.WEAK
        ):
            raise PydanticCustomError(
                "link_rule", "a link by time is always weak"
            )
        if self.permanent and self.match != (LinkMatch.VALUE,):
            raise PydanticCustomError(
                "link_rule", "a permanent identifier is equal by value alone"
            )
        for name, kinds in _KINDS_BY_FIELD.items():
            if getattr(self, name) is not None and self.kind not in kinds:
                raise PydanticCustomError(
                    "link_rule",
                    "a rule of this kind has no field {field}",
                    {"field": name},
                )
        return self

    @property
    def triggers(self) -> tuple[MessageType, ...]:
        """The messages in `on`, which can be one name or a list."""
        if self.on is None:
            return ()
        return (self.on,) if isinstance(self.on, str) else self.on


class LinkRules(RootModel[NonEmptyTuple[LinkRule]]):
    """One file of `content/adapters/correlation/`."""

    model_config = ConfigDict(frozen=True, strict=True)
