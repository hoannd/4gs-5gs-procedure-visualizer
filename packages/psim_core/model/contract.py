"""Base class and field types of all data that PSIM writes or reads.

The JSON Schema files in `schemas/` come from these classes. The contract is
annex Z.2 of SAD-PSIM-001.
"""

import base64
import binascii
import json
from typing import Annotated, Final, Literal, Self, TypeVar

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    GetCoreSchemaHandler,
    PlainSerializer,
    ValidationError,
    WithJsonSchema,
)
from pydantic_core import CoreSchema, PydanticCustomError

from psim_core.model.errors import InputDataError

T = TypeVar("T")


class Contract(BaseModel):
    """An immutable object with exact types and no unknown field."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        serialize_by_alias=True,
        validate_by_alias=True,
        validate_by_name=True,
    )

    @classmethod
    def from_json(cls, text: str | bytes) -> Self:
        """Build the object from the text of a JSON file.

        Raises:
            InputDataError: The text is not JSON or breaks the contract.
        """
        try:
            return cls.model_validate_json(text)
        except ValidationError as err:
            # The input values stay out: they can hold subscriber data.
            details = "; ".join(
                f"{'.'.join(map(str, error['loc'])) or 'document'}: "
                f"{error['type']}"
                for error in err.errors(
                    include_input=False,
                    include_url=False,
                    include_context=False,
                )
            )
            raise InputDataError(
                f"not a valid {cls.__name__}: {details}"
            ) from None

    @classmethod
    def from_document(cls, document: object) -> Self:
        """Build the object from lists and dictionaries, such as YAML data.

        Raises:
            InputDataError: The document has a type that JSON does not have,
                or it breaks the contract.
        """
        try:
            text = json.dumps(document, allow_nan=False)
        except (TypeError, ValueError, RecursionError) as err:
            raise InputDataError(
                f"{cls.__name__} has a value that JSON cannot hold"
            ) from err
        return cls.from_json(text)

    def to_json(self) -> bytes:
        """Return the bytes of the JSON file, the same on every machine."""
        document = self.model_dump(mode="json")
        text = json.dumps(document, ensure_ascii=False, indent=2)
        return f"{text}\n".encode()


class _NeverNull:
    """Refuse `null` in a file, and leave it out of the JSON Schema.

    A validator function cannot do this work. Pydantic gives it Python lists,
    and a tuple with exact types refuses a list.
    """

    def __get_pydantic_core_schema__(
        self, source: object, handler: GetCoreSchemaHandler
    ) -> CoreSchema:
        """Return the schema of the value, without the choice of `None`."""
        schema = handler(source)
        if schema["type"] != "nullable":
            raise TypeError("write Omittable[T] around the whole type")
        inner: CoreSchema = schema["schema"]
        return inner


def _is_none(value: object) -> bool:
    return value is None


# A field that may be absent but is never `null` in a file. In Python its
# value is None when it is absent. Write `name: Omittable[str] = None`.
Omittable = Annotated[
    T | None,
    _NeverNull(),
    Field(exclude_if=_is_none),
]


def _check_unique[Item](items: tuple[Item, ...]) -> tuple[Item, ...]:
    if len(set(items)) != len(items):
        raise PydanticCustomError("unique_items", "an item occurs twice")
    return items


_UNIQUE_ITEMS: Final = Field(json_schema_extra={"uniqueItems": True})

NonEmptyTuple = Annotated[tuple[T, ...], Field(min_length=1)]
UniqueTuple = Annotated[
    tuple[T, ...], AfterValidator(_check_unique), _UNIQUE_ITEMS
]
UniqueNonEmptyTuple = Annotated[
    tuple[T, ...],
    Field(min_length=1),
    AfterValidator(_check_unique),
    _UNIQUE_ITEMS,
]
# A file writes one value without a list, so a list has two or more.
UniqueSeveralTuple = Annotated[
    tuple[T, ...],
    Field(min_length=2),
    AfterValidator(_check_unique),
    _UNIQUE_ITEMS,
]


def _decode_base64(value: object) -> object:
    if not isinstance(value, str):
        return value
    try:
        return base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as err:
        raise PydanticCustomError("base64", "the text is not base64") from err


def _encode_base64(value: bytes) -> str:
    return base64.b64encode(value).decode("ascii")


Base64Data = Annotated[
    bytes,
    BeforeValidator(_decode_base64),
    PlainSerializer(_encode_base64, return_type=str),
    WithJsonSchema({"type": "string", "contentEncoding": "base64"}),
]


def _refuse_bool(value: object) -> object:
    # In Python, True is equal to 1, so a number would accept it.
    if isinstance(value, bool):
        raise PydanticCustomError("int_type", "a boolean is not a number")
    return value


REFUSE_BOOL: Final = BeforeValidator(_refuse_bool)

FirstVersion = Annotated[Literal[1], REFUSE_BOOL]

Count = Annotated[int, Field(ge=0)]

# JSON has one type of number, so a file can write 1 in place of 1.0.
NonNegativeNumber = Annotated[float, Field(ge=0, strict=False), REFUSE_BOOL]
Fraction = Annotated[float, Field(ge=0, le=1, strict=False), REFUSE_BOOL]
