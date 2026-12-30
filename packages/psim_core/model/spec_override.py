"""What a person adds to a generated Spec Entry (SAD-PSIM-001, D.5.6)."""

from typing import Annotated, Literal, Self

from pydantic import Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.content_files import CalendarDate
from psim_core.model.contract import (
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
    UniqueNonEmptyTuple,
)
from psim_core.model.identifiers import MessageType
from psim_core.model.spec_entry import SpecIE

_Text = Annotated[str, Field(min_length=1)]
# The IDs from the message to the IE with `/` between them. The files with
# the differences have the same form.
IEPath = _Text


class IEOverride(Contract):
    """Additions to one IE. No field here can change the structure."""

    ie: IEPath
    name: Omittable[_Text] = None
    # Clause that defines the IE.
    ref: Omittable[_Text] = None
    field_hints: Omittable[UniqueNonEmptyTuple[str]] = None
    # Parts of an IE that the generator does not open.
    children: Omittable[NonEmptyTuple[SpecIE]] = None

    @model_validator(mode="after")
    def _check_content(self) -> Self:
        if self.model_fields_set == {"ie"}:
            raise PydanticCustomError(
                "empty_override", "the override of an IE adds nothing"
            )
        return self


class PresenceException(Contract):
    """IEs whose presence the source of the generator does not give.

    This is the only way to change a presence. The report of the changes
    shows each exception with its reason.
    """

    reason: _Text
    presence: Literal["M", "O", "C"]
    # Place of the condition, such as a table. It is only for `C`.
    condition: Omittable[_Text] = None
    ies: UniqueNonEmptyTuple[IEPath]

    @model_validator(mode="after")
    def _check_condition(self) -> Self:
        if (self.presence == "C") != (self.condition is not None):
            raise PydanticCustomError(
                "exception_condition", "presence C, and only C, has a condition"
            )
        return self


class EntryReview(Contract):
    """The person who compared the entry with the spec."""

    reviewed_by: _Text
    reviewed_on: CalendarDate
    # Hash of the entry that the person saw. The build gives the current one.
    entry_hash: Annotated[str, Field(pattern=r"^[0-9a-f]{12}$")]


class SpecOverride(Contract):
    """A file `content/spec-catalog/overrides/<spec_key>.yaml`."""

    schema_version: FirstVersion
    spec_key: MessageType
    name: Omittable[_Text] = None
    direction: Omittable[_Text] = None
    ies: tuple[IEOverride, ...] = ()
    exceptions: tuple[PresenceException, ...] = ()
    review: Omittable[EntryReview] = None

    @model_validator(mode="after")
    def _check_paths(self) -> Self:
        for paths in (
            [item.ie for item in self.ies],
            [path for item in self.exceptions for path in item.ies],
        ):
            if len(set(paths)) != len(paths):
                raise PydanticCustomError(
                    "override_path", "an IE occurs twice in the file"
                )
        return self
