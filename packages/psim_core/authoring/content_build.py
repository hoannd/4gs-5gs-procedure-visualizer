"""Make the files of a build from content that has no error."""

from collections.abc import Iterable, Mapping
from pathlib import PurePosixPath
from typing import Any, Final

from psim_core.authoring.content_set import ContentSet
from psim_core.model.content_files import (
    LifelinesFile,
    StatesFile,
    StoryFile,
    TopologyFile,
)
from psim_core.model.content_values import UEState
from psim_core.model.errors import NotFoundError
from psim_core.model.scenario import (
    BuiltLifeline,
    BuiltScreen,
    BuiltVariant,
    IndexedVariant,
    MessageStep,
    ScenarioIndex,
    ScenarioVariant,
    Screen,
    ScreenLifeline,
    StateStep,
    Step,
)
from psim_core.model.spec_entry import IndexedSpecEntry, SpecIndex

_INDEXED_FIELDS: Final = (
    "variant",
    "title",
    "summary",
    "scope",
    "counterpart",
    "before",
    "after",
)


def build_variant(
    content: ContentSet, variant: ScenarioVariant, content_rev: str
) -> BuiltVariant:
    """Return the variant with all references to lifelines resolved.

    Raises:
        NotFoundError: The content has no `lifelines.yaml`.
    """
    vocabulary = content.get_model(LifelinesFile)
    if vocabulary is None:
        raise NotFoundError("the content has no lifelines.yaml")
    fields = _list_written_fields(variant, ScenarioVariant.model_fields)
    del fields["screens"]
    return BuiltVariant(
        **fields,
        schema_version=1,
        content_rev=content_rev,
        screens=tuple(
            _build_screen(screen, vocabulary) for screen in variant.screens
        ),
    )


def _list_written_fields(
    variant: ScenarioVariant, names: Iterable[str]
) -> dict[str, Any]:
    """Return the fields that the author wrote.

    A field that is absent stays absent, because the contract has no null.
    """
    values = {name: getattr(variant, name) for name in names}
    return {name: value for name, value in values.items() if value is not None}


def _build_screen(screen: Screen, vocabulary: LifelinesFile) -> BuiltScreen:
    return BuiltScreen(
        key=screen.key,
        title=screen.title,
        lifelines=tuple(
            _build_lifeline(item, vocabulary) for item in screen.lifelines
        ),
        phases=screen.phases,
        steps=tuple(
            _build_step(step, screen, vocabulary) for step in screen.steps
        ),
    )


def _build_step(step: Step, screen: Screen, vocabulary: LifelinesFile) -> Step:
    """Name the node that a message goes through, if there is only one."""
    if not isinstance(step, MessageStep) or step.through is not None:
        return step
    passed = list_passed_lifelines(step, screen, vocabulary)
    if len(passed) != 1:
        return step
    return step.model_copy(update={"through": passed[0]})


def list_passed_lifelines(
    step: MessageStep, screen: Screen, vocabulary: LifelinesFile
) -> list[str]:
    """Return the lifelines that the message of a step can go through."""
    types = vocabulary.passes.get(step.interface, ())
    return [
        key
        for key in screen.list_lifeline_keys()
        if key not in {step.from_, step.to}
        and vocabulary.get_node_type(key) in types
    ]


def _build_lifeline(
    item: str | ScreenLifeline, vocabulary: LifelinesFile
) -> BuiltLifeline:
    entry = ScreenLifeline(key=item) if isinstance(item, str) else item
    role = vocabulary.roles.get(entry.key)
    lifeline = vocabulary.lifelines[role.base if role else entry.key]
    return BuiltLifeline(
        key=entry.key,
        label=role.label if role else lifeline.label,
        type=lifeline.type,
        group=lifeline.group,
        group_label=vocabulary.groups[lifeline.group].label,
        collapsed=bool(entry.collapsed),
    )


def build_scenario_files(
    content: ContentSet, content_rev: str
) -> Mapping[PurePosixPath, bytes]:
    """Return the files below `scenario/<content_rev>/` (B.7.4)."""
    files = {}
    indexed = []
    for variant in sorted(
        (file.model for file in content.list_files(ScenarioVariant)),
        key=_get_sort_key,
    ):
        path = PurePosixPath(f"{variant.variant}.json")
        built = build_variant(content, variant, content_rev)
        files[path] = built.to_json()
        indexed.append(
            IndexedVariant(
                **_list_written_fields(variant, _INDEXED_FIELDS),
                states_between=_list_states_between(variant),
                path=str(path),
                screens=tuple(screen.key for screen in variant.screens),
            )
        )
    index = ScenarioIndex(
        schema_version=1,
        content_rev=content_rev,
        story=content.get_model(StoryFile),
        topologies=tuple(
            file.model for file in content.list_files(TopologyFile)
        ),
        states=content.get_model(StatesFile),
        variants=tuple(indexed),
    )
    files[PurePosixPath("index.json")] = index.to_json()
    return files


def _list_states_between(variant: ScenarioVariant) -> tuple[UEState, ...]:
    """Return the states that the UE enters and leaves again (table E2-3)."""
    current = variant.before.list_values()
    ends = (current, variant.after.list_values())
    between: list[dict[str, str]] = []
    for screen in variant.screens:
        for step in screen.steps:
            if isinstance(step, StateStep):
                current = {**current, **step.set.list_values()}
                if current not in ends:
                    between.append(current)
    return tuple(UEState.model_validate(values) for values in between)


def _get_sort_key(variant: ScenarioVariant) -> tuple[str, int, str]:
    generation, name = variant.variant.split("/")
    return generation, int(name[:-1]), name[-1]


def build_spec_files(
    content: ContentSet, content_rev: str
) -> Mapping[PurePosixPath, bytes]:
    """Return the files below `spec/<content_rev>/` (B.7.4)."""
    entries = content.map_spec_entries()
    files = {
        PurePosixPath(f"{key}.json"): entry.to_json()
        for key, entry in entries.items()
    }
    index = SpecIndex(
        schema_version=1,
        content_rev=content_rev,
        entries=tuple(
            IndexedSpecEntry(
                spec_key=key,
                name=entries[key].name,
                path=f"{key}.json",
                reviewed=entries[key].generated.reviewed,
            )
            for key in sorted(entries)
        ),
    )
    files[PurePosixPath("index.json")] = index.to_json()
    return files
