"""Scenario: the file of one variant, and what the build makes from it.

The DSL is in SAD-PSIM-001, chapter D.1. The contract is Z.2.1. The model
checks one file. `psim_core.authoring` checks the rules between files.
"""

import operator
from collections.abc import Mapping
from enum import StrEnum
from typing import Annotated, Any, Final, Literal, Self

from pydantic import ConfigDict, Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.content_files import (
    StatesFile,
    StoryFile,
    TopologyFile,
)
from psim_core.model.content_values import (
    ContentKey,
    SpecDocument,
    SpecStep,
    Text,
    TunnelState,
    UEState,
    describe_one_of,
    require_one_of,
)
from psim_core.model.contract import (
    Contract,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.identifiers import MessageType, VariantKey

ScreenKey = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*$")]
LocalStepId = Annotated[str, Field(pattern=r"^s[0-9]+[a-z]?$")]


class Scope(StrEnum):
    """When the variant is written. P1 is the main path of the story."""

    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


class SpecReference(Contract):
    """Place in a stage 2 spec that describes a step (table D1-7)."""

    doc: SpecDocument
    clause: str
    step: Omittable[SpecStep] = None
    title: Omittable[str] = None
    release: Omittable[str] = None


class ContentSource(Contract):
    """Document other than a spec. Only its name is given (CR-04)."""

    kind: str
    ref: str


_MATCH_CHOICES: Final = (("msg_type",), ("any",))


class StepMatch(Contract):
    """Which message of a trace is the evidence of a step (table D1-4)."""

    model_config = ConfigDict(
        json_schema_extra=describe_one_of(*_MATCH_CHOICES)
    )

    msg_type: Omittable[MessageType] = None
    where: Omittable[Mapping[str, str]] = None
    any: Omittable[Annotated[tuple[StepMatch, ...], Field(min_length=2)]] = None
    multi: Omittable[bool] = None
    via: Omittable[tuple[str, ...]] = None

    @model_validator(mode="after")
    def _check_choice(self) -> Self:
        require_one_of(self, *_MATCH_CHOICES)
        return self

    def list_message_types(self) -> list[str]:
        """Return the message type of each choice, in the order of the file."""
        if self.msg_type is not None:
            return [self.msg_type]
        return [
            name
            for choice in self.any or ()
            for name in choice.list_message_types()
        ]


class KeyIE(Contract):
    """IE that has a meaning at this step."""

    ie: str
    expect: Omittable[str] = None
    why: Omittable[Text] = None


class _Step(Contract):
    """Fields that all kinds of steps have."""

    id: LocalStepId
    label: Text
    text: Omittable[Text] = None
    spec_ref: Omittable[SpecReference] = None
    counterpart: Omittable[str] = None
    same_as: Omittable[str] = None


_MESSAGE_RULES: Final[dict[str, Any]] = {
    "if": {
        "properties": {"observable": {"const": False}},
        "required": ["observable"],
    },
    "then": {"not": {"required": ["match"]}},
    "else": {"required": ["match", "spec"]},
}


class MessageStep(_Step):
    """Arrow between two lifelines. Only this kind has evidence."""

    model_config = ConfigDict(json_schema_extra=_MESSAGE_RULES)

    kind: Literal["message"]
    from_: Annotated[str, Field(alias="from")]
    to: str
    interface: str
    # The lifeline that the message goes through without an end there. The
    # build finds it when the screen has only one node of the right type.
    through: Omittable[str] = None
    match: Omittable[StepMatch] = None
    spec: Omittable[str] = None
    key_ies: tuple[KeyIE, ...] = ()
    optional: bool = False
    observable: bool = True
    spec_ref: SpecReference

    @model_validator(mode="after")
    def _check_observable(self) -> Self:
        if not self.observable:
            if self.match is not None:
                raise PydanticCustomError(
                    "observable",
                    "a message that no trace contains has no match",
                )
        elif self.match is None or self.spec is None:
            raise PydanticCustomError(
                "observable", "the message needs match and spec"
            )
        return self


class ActionStep(_Step):
    """Box on one lifeline: what a node does or decides."""

    kind: Literal["action"]
    at: str


class TimerStep(_Step):
    """Event of a timer on one lifeline."""

    kind: Literal["timer"]
    at: str
    timer: str
    event: Literal["start", "stop", "expire"]
    # The timer still runs when the variant ends.
    carries_over: Omittable[bool] = None


class StateStep(_Step):
    """Change of the state of the UE, shown on one lifeline."""

    kind: Literal["state"]
    at: str
    set: UEState


class NoteStep(_Step):
    """Note over one or more lifelines."""

    kind: Literal["note"]
    over: tuple[str, ...]
    text: Text


class TunnelStep(_Step):
    """Change of a tunnel between two lifelines."""

    kind: Literal["tunnel"]
    between: tuple[str, str]
    name: str
    event: Literal["established", "modified", "released", "buffering"]


Step = Annotated[
    MessageStep | ActionStep | TimerStep | StateStep | NoteStep | TunnelStep,
    Field(discriminator="kind"),
]


class Phase(Contract):
    """Group of steps that follow each other."""

    key: str
    title: Text
    from_: Annotated[LocalStepId, Field(alias="from")]
    to: LocalStepId


class ScreenLifeline(Contract):
    """Lifeline of a screen. A collapsed one is hidden at the start."""

    key: str
    collapsed: Omittable[bool] = None


class _Screen(Contract):
    key: ScreenKey
    title: Text


class Screen(_Screen):
    """One sequence diagram, as the author writes it."""

    lifelines: Annotated[tuple[str | ScreenLifeline, ...], Field(min_length=2)]
    phases: tuple[Phase, ...] = ()
    steps: NonEmptyTuple[Step]

    def list_lifeline_keys(self) -> list[str]:
        """Return the keys of the lifelines, from left to right."""
        return [
            item if isinstance(item, str) else item.key
            for item in self.lifelines
        ]


class TunnelStates(Contract):
    """State of each tunnel before and after the variant."""

    before: Omittable[Mapping[str, TunnelState]] = None
    after: Omittable[Mapping[str, TunnelState]] = None


class _Variant(Contract):
    variant: VariantKey
    title: Text
    summary: Text
    scope: Scope
    spec_refs: NonEmptyTuple[SpecReference]
    sources: tuple[ContentSource, ...] = ()
    # A variant without messages in the core has no signature (C.7.3).
    signature: Omittable[str] = None
    counterpart: Omittable[str] = None
    before: UEState
    after: UEState
    tunnels: Omittable[TunnelStates] = None


class ScenarioVariant(_Variant):
    """The file of one variant in a Scenario Pack."""

    screens: NonEmptyTuple[Screen]


class BuiltLifeline(Contract):
    """Lifeline with everything that the renderer needs to draw it."""

    key: str
    label: str
    type: ContentKey
    group: ContentKey
    group_label: Text
    collapsed: bool


class BuiltScreen(_Screen):
    """Screen whose references to `lifelines.yaml` are resolved."""

    lifelines: tuple[BuiltLifeline, ...]
    phases: tuple[Phase, ...]
    steps: tuple[Step, ...]


class BuiltVariant(_Variant):
    """The file `scenario/<content_rev>/<generation>/<id>.json`."""

    schema_version: FirstVersion
    content_rev: str
    screens: tuple[BuiltScreen, ...]


class IndexedVariant(Contract):
    """What the page of a case shows about a variant (table D2-5)."""

    variant: VariantKey
    path: str
    title: Text
    summary: Text
    scope: Scope
    counterpart: Omittable[str] = None
    before: UEState
    after: UEState
    # What the UE is for a moment, when it is not `before` or `after`.
    states_between: tuple[UEState, ...] = Field(
        default=(), exclude_if=operator.not_
    )
    screens: tuple[ScreenKey, ...]


class ScenarioIndex(Contract):
    """The file `scenario/<content_rev>/index.json` (table B7-2).

    A part of the story is `null` until its file exists.
    """

    schema_version: FirstVersion
    content_rev: str
    story: StoryFile | None
    topologies: tuple[TopologyFile, ...]
    states: StatesFile | None
    variants: tuple[IndexedVariant, ...]
