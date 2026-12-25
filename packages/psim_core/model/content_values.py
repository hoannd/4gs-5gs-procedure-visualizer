"""Values that several files of the content use (Z.2.1 and Z.2.10)."""

from collections.abc import Mapping
from enum import StrEnum
from typing import Annotated, Any, Final, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    GetJsonSchemaHandler,
    model_validator,
)
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema, PydanticCustomError

from psim_core.model.contract import REFUSE_BOOL, Contract, Omittable

DEFAULT_LANGUAGE: Final = "vi"


def _add_language(value: object) -> object:
    # An empty text stays a text, so the next check refuses it.
    if isinstance(value, str) and value:
        return {DEFAULT_LANGUAGE: value}
    return value


def _check_language(value: Mapping[str, str]) -> Mapping[str, str]:
    if DEFAULT_LANGUAGE not in value:
        raise PydanticCustomError(
            "language",
            "the text needs the language {language}",
            {"language": DEFAULT_LANGUAGE},
        )
    return value


class _TextSchema:
    """Describe what an author writes, and what the build writes."""

    def __get_pydantic_json_schema__(
        self, schema: CoreSchema, handler: GetJsonSchemaHandler
    ) -> JsonSchemaValue:
        """Return a text or a table by language, or only the table."""
        table = {
            "type": "object",
            "required": [DEFAULT_LANGUAGE],
            "additionalProperties": {"type": "string"},
        }
        if handler.mode == "serialization":
            return table
        return {"oneOf": [{"type": "string", "minLength": 1}, table]}


# An author writes one string in Vietnamese, or a table by language. The
# model always holds the table, so the frontend sees one form.
Text = Annotated[
    Mapping[str, str],
    AfterValidator(_check_language),
    BeforeValidator(_add_language),
    _TextSchema(),
]

ContentKey = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_-]*$")]
SpecDocument = Annotated[str, Field(pattern=r"^TS [0-9]{2}\.[0-9]{3}$")]
SpecStep = Annotated[int | str, REFUSE_BOOL]
Generation = Literal["4g", "5g"]


class UEState(Contract):
    """Values of the state of a UE (table D1-6). One value or more."""

    model_config = ConfigDict(json_schema_extra={"minProperties": 1})

    emm: Omittable[Literal["EMM-DEREGISTERED", "EMM-REGISTERED"]] = None
    ecm: Omittable[Literal["ECM-IDLE", "ECM-CONNECTED"]] = None
    rm: Omittable[Literal["RM-DEREGISTERED", "RM-REGISTERED"]] = None
    cm: Omittable[Literal["CM-IDLE", "CM-CONNECTED"]] = None
    rrc: Omittable[
        Literal[
            "RRC-IDLE",
            "RRC-CONNECTED",
            "RRC_IDLE",
            "RRC_INACTIVE",
            "RRC_CONNECTED",
        ]
    ] = None

    @model_validator(mode="after")
    def _check_not_empty(self) -> UEState:
        if not self.model_fields_set:
            raise PydanticCustomError("ue_state", "give one value or more")
        return self

    def list_values(self) -> dict[str, str]:
        """Return the values that are present, by the name of the field."""
        return self.model_dump(mode="json")


class TunnelState(StrEnum):
    """State of a tunnel before and after a variant."""

    NONE = "none"
    ESTABLISHED = "established"
    RELEASED = "released"
    BUFFERING = "buffering"


def require_one_of(model: BaseModel, *choices: tuple[str, ...]) -> None:
    """Refuse an object that does not fit exactly one choice of fields.

    Raises:
        PydanticCustomError: No choice fits, or more than one.
    """
    fitting = [
        choice
        for choice in choices
        if all(getattr(model, name) is not None for name in choice)
    ]
    if len(fitting) != 1:
        raise PydanticCustomError(
            "one_of",
            "give exactly one of: {choices}",
            {"choices": "; ".join(" with ".join(item) for item in choices)},
        )


def describe_one_of(*choices: tuple[str, ...]) -> dict[str, Any]:
    """Return the JSON Schema rule of `require_one_of`."""
    return {"oneOf": [{"required": list(choice)} for choice in choices]}
