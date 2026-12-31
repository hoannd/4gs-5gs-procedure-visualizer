"""Files that all variants of a Scenario Pack share (Z.2.10)."""

import operator
from collections.abc import Mapping
from datetime import date
from enum import StrEnum
from typing import Annotated, Final, Self

from pydantic import (
    AfterValidator,
    ConfigDict,
    Field,
    RootModel,
    model_validator,
)
from pydantic_core import PydanticCustomError

from psim_core.model.content_values import (
    ContentKey,
    Generation,
    SpecDocument,
    SpecStep,
    Text,
    UEState,
    describe_one_of,
    require_one_of,
)
from psim_core.model.contract import (
    REFUSE_BOOL,
    Contract,
    Count,
    FirstVersion,
    NonEmptyTuple,
    Omittable,
)
from psim_core.model.identifiers import VariantKey

CaseNumber = Annotated[int, Field(ge=1, le=11), REFUSE_BOOL]
Cell = tuple[Count, Count]


class Lifeline(Contract):
    """One kind of node, with the type that the Topology Map uses."""

    label: str
    type: ContentKey
    group: ContentKey


class LifelineRole(Contract):
    """Lifeline that occurs twice in a screen, such as source and target."""

    label: str
    base: ContentKey


class LifelineGroup(Contract):
    """Frame around several lifelines."""

    label: Text


class LifelinesFile(Contract):
    """The file `lifelines.yaml`."""

    lifelines: Annotated[Mapping[ContentKey, Lifeline], Field(min_length=1)]
    roles: Mapping[ContentKey, LifelineRole] = Field(default_factory=dict)
    groups: Mapping[ContentKey, LifelineGroup]
    # From an interface to the types of the nodes that its messages go through.
    passes: Mapping[str, NonEmptyTuple[ContentKey]] = Field(
        default_factory=dict, exclude_if=operator.not_
    )

    def get_node_type(self, key: str) -> str:
        """Return the type of the node of a lifeline or of a role."""
        role = self.roles.get(key)
        return self.lifelines[role.base if role else key].type


class Grid(Contract):
    """Size of the map in cells."""

    cols: Annotated[int, Field(ge=1), REFUSE_BOOL]
    rows: Annotated[int, Field(ge=1), REFUSE_BOOL]


class MapArea(Contract):
    """Rectangle on the map: left, top, right and bottom."""

    key: ContentKey
    label: Text
    cells: tuple[Count, Count, Count, Count]
    parent: Omittable[ContentKey] = None
    # A frame around nodes that serve all cities. It is not a place.
    shared: Omittable[bool] = None


class MapNode(Contract):
    """Node on the map, in the middle of its cell."""

    key: ContentKey
    lifeline: ContentKey
    label: Text
    at: Cell
    area: Omittable[ContentKey] = None
    # The map shows a hidden node only after a person asks for it.
    hidden: Omittable[bool] = None


class MapPoint(Contract):
    """Place on a path that is not a node."""

    key: ContentKey
    at: Cell


class MapLink(Contract):
    """Line between two nodes."""

    from_: Annotated[ContentKey, Field(alias="from")]
    to: ContentKey
    interface: str
    # Cells where the line turns, in the order from `from` to `to`.
    via: Omittable[NonEmptyTuple[Cell]] = None
    # The variants that use a link which most of the story does not use.
    only_for: Omittable[NonEmptyTuple[VariantKey]] = None
    # The map shows a hidden link only with a variant of `only_for`.
    hidden: Omittable[bool] = None


class MapBus(Contract):
    """Horizontal line that joins many nodes, each by a vertical line."""

    interface: str
    row: Count
    cols: tuple[Count, Count]
    nodes: Annotated[tuple[ContentKey, ...], Field(min_length=2)]


class UEStart(Contract):
    """Where the story starts."""

    at: ContentKey
    state: UEState


class MapUE(Contract):
    """The UE of the story."""

    start: UEStart
    tai_list: NonEmptyTuple[ContentKey]


_HOTSPOT_CHOICES: Final = (("at",), ("path",))


class Hotspot(Contract):
    """Place where a person opens a case.

    The UE is at the end of `path` after the case.
    """

    model_config = ConfigDict(
        json_schema_extra=describe_one_of(*_HOTSPOT_CHOICES)
    )

    case: CaseNumber
    label: Text
    at: Omittable[ContentKey] = None
    path: Omittable[Annotated[tuple[ContentKey, ...], Field(min_length=2)]] = (
        None
    )
    # The new list of areas, if the case replaces the one that the UE has.
    tai_list: Omittable[NonEmptyTuple[ContentKey]] = None

    @model_validator(mode="after")
    def _check_choice(self) -> Self:
        require_one_of(self, *_HOTSPOT_CHOICES)
        return self


class TopologyFile(Contract):
    """The file `topology-4g.yaml` or `topology-5g.yaml`.

    This is the map of the story, not the Topology Map of a trace.
    """

    generation: Generation
    grid: Grid
    areas: tuple[MapArea, ...]
    nodes: NonEmptyTuple[MapNode]
    points: tuple[MapPoint, ...] = ()
    links: tuple[MapLink, ...]
    buses: tuple[MapBus, ...] = Field(default=(), exclude_if=operator.not_)
    ue: MapUE
    hotspots: tuple[Hotspot, ...]


def _check_titles(value: Mapping[str, Text]) -> Mapping[str, Text]:
    if not {"4g", "5g"} <= value.keys():
        raise PydanticCustomError("titles", "give a title for 4g and for 5g")
    return value


CaseTitles = Annotated[
    Mapping[str, Text],
    AfterValidator(_check_titles),
    Field(json_schema_extra={"required": ["4g", "5g"]}),
]


class StoryCase(Contract):
    """One case of the story."""

    no: CaseNumber
    title: CaseTitles
    story: Text


class JourneyStage(Contract):
    """One stage of the story. A case may occur more than once."""

    case: CaseNumber
    variants: Omittable[Mapping[Generation, NonEmptyTuple[VariantKey]]] = None
    note: Omittable[Text] = None


class StoryException(Contract):
    """Variant that leaves the graph of states, with the reason."""

    variant: VariantKey
    reason: Text


class PlannedVariant(Contract):
    """Variant that has no file yet. The page of its case names it."""

    variant: VariantKey
    title: Text


class StoryBranch(Contract):
    """Variants that leave the main way of the story (D.2.5)."""

    # A key of `states.yaml`: the state that the main way never has.
    state: ContentKey
    title: Text
    text: Text
    variants: NonEmptyTuple[VariantKey]


class StoryFile(Contract):
    """The file `story.yaml`."""

    cases: NonEmptyTuple[StoryCase]
    journey: NonEmptyTuple[JourneyStage]
    exceptions: tuple[StoryException, ...] = ()
    branches: tuple[StoryBranch, ...] = Field(
        default=(), exclude_if=operator.not_
    )
    planned: tuple[PlannedVariant, ...] = Field(
        default=(), exclude_if=operator.not_
    )


class StateShape(StrEnum):
    """Shape of the UE symbol, so that color is not the only sign."""

    DASHED_OUTLINE = "dashed_outline"
    SOLID_WAVE = "solid_wave"
    SOLID = "solid"
    HALF_WAVE = "half_wave"


class DisplayedState(Contract):
    """How the UE looks in one state."""

    label: Text
    color: ContentKey
    shape: StateShape
    when: Annotated[Mapping[Generation, UEState], Field(min_length=1)]


class StatesFile(Contract):
    """The file `states.yaml`."""

    states: Annotated[Mapping[ContentKey, DisplayedState], Field(min_length=1)]


class VerifiedSpec(Contract):
    """Exact place that a person opened."""

    doc: SpecDocument
    version: str
    clause: str
    step: Omittable[SpecStep] = None


def _check_date(value: str) -> str:
    try:
        date.fromisoformat(value)
    except ValueError as err:
        raise PydanticCustomError(
            "date", "write the date as 2027-01-05"
        ) from err
    return value


CalendarDate = Annotated[
    str,
    AfterValidator(_check_date),
    Field(json_schema_extra={"format": "date"}),
]


class Verification(Contract):
    """Proof that a person compared one step with the spec (D.6.4)."""

    step: Annotated[
        str,
        Field(
            pattern=r"^(4g|5g)/([1-9]|1[01])[a-d]/[a-z][a-z0-9_]*/s[0-9]+[a-z]?$"
        ),
    ]
    step_hash: Annotated[str, Field(pattern=r"^[0-9a-f]{12}$")]
    spec: VerifiedSpec
    verified_by: str
    verified_on: CalendarDate
    note: Omittable[Text] = None


class VerificationFile(RootModel[tuple[Verification, ...]]):
    """The file `verification.yaml`."""

    model_config = ConfigDict(frozen=True, strict=True)


class PackManifest(Contract):
    """The file `pack.yaml` of the core pack (D.1.1).

    `schema_version` is the version of all files that a person writes.
    """

    pack: Annotated[str, Field(pattern=r"^[a-z][a-z0-9]*$")]
    schema_version: FirstVersion
    baseline_release: Annotated[int, Field(ge=1), REFUSE_BOOL]
    languages: NonEmptyTuple[str]


_INTERFACE_CHOICES: Final = (("between",), ("among",))


class InterfaceRule(Contract):
    """Node types that an interface joins (table C5-6)."""

    model_config = ConfigDict(
        json_schema_extra=describe_one_of(*_INTERFACE_CHOICES)
    )

    interface: str
    # Exact pairs, in any direction.
    between: Omittable[NonEmptyTuple[tuple[ContentKey, ContentKey]]] = None
    # Any two of these types, such as the functions on a service bus.
    among: Omittable[Annotated[tuple[ContentKey, ...], Field(min_length=2)]] = (
        None
    )

    @model_validator(mode="after")
    def _check_choice(self) -> Self:
        require_one_of(self, *_INTERFACE_CHOICES)
        return self

    def joins(self, left: str, right: str) -> bool:
        """Tell whether the interface can join two node types."""
        if self.among is not None:
            return {left, right} <= set(self.among)
        return any(
            pair in {(left, right), (right, left)}
            for pair in self.between or ()
        )


class InterfaceRules(Contract):
    """The file `content/adapters/interfaces.yaml`."""

    interfaces: NonEmptyTuple[InterfaceRule]
