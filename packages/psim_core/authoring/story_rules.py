"""Rules for the story: its variants exist, and no stage jumps (D.2.4)."""

from collections.abc import Iterator, Mapping, Sequence, Set
from typing import Final, get_args

from psim_core.authoring.content_issue import ContentIssue, ContentRule
from psim_core.authoring.content_set import ContentFile, ContentSet
from psim_core.model.content_files import StatesFile, StoryFile
from psim_core.model.content_values import Generation, UEState
from psim_core.model.scenario import ScenarioVariant

_GENERATIONS: Final[tuple[Generation, ...]] = get_args(Generation)

# Figure D2-3: the keys of `states.yaml` before and after each case.
_CHANGES: Final[Mapping[int, Set[tuple[str, str]]]] = {
    1: {("off", "connected")},
    2: {("connected", "off"), ("idle", "off")},
    3: {("connected", "idle")},
    4: {("idle", "connected")},
    5: {("idle", "idle")},
    6: {("connected", "connected")},
    7: {("idle", "idle")},
    8: {("connected", "connected")},
    9: {("idle", "idle")},
    10: {("connected", "off"), ("idle", "off")},
    11: {("off", "connected")},
}
# Figure D2-5: what RRC_INACTIVE adds. `states.yaml` has it for 5GS only.
_INACTIVE_CHANGES: Final[Mapping[int, Set[tuple[str, str]]]] = {
    3: {("connected", "inactive")},
    4: {("inactive", "connected")},
    7: {("inactive", "inactive")},
}


def list_story_reference_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return stages that name a wrong variant, or no variant at all."""
    known = content.map_variants()
    for file in content.list_files(StoryFile):
        shown: set[int] = set()
        for index, stage in enumerate(file.model.journey):
            location = ("journey", index)
            if stage.variants is None and stage.case not in shown:
                message = (
                    f"no earlier stage gives the variants of case {stage.case}"
                )
                yield file.report(
                    ContentRule.REFERENCE_STORY, location, message
                )
            shown.add(stage.case)
            for generation, names in (stage.variants or {}).items():
                for message in _list_name_errors(
                    generation, stage.case, names, known.keys()
                ):
                    yield file.report(
                        ContentRule.REFERENCE_STORY,
                        (*location, "variants", generation),
                        message,
                    )


def list_story_plan_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return lines of `planned` and `branches` that are out of date."""
    known = content.map_variants()
    states = content.get_model(StatesFile)
    for file in content.list_files(StoryFile):
        planned: set[str] = set()
        for index, item in enumerate(file.model.planned):
            if item.variant in known or item.variant in planned:
                yield file.report(
                    ContentRule.REFERENCE_STORY,
                    ("planned", index),
                    f"{item.variant} is not a plan any more, or is here "
                    "twice: remove this line",
                )
            planned.add(item.variant)
        for index, branch in enumerate(file.model.branches):
            location = ("branches", index)
            if states is not None and branch.state not in states.states:
                yield file.report(
                    ContentRule.REFERENCE_STORY,
                    location,
                    f"no state {branch.state} in states.yaml",
                )
            for name in branch.variants:
                if name not in known and name not in planned:
                    yield file.report(
                        ContentRule.REFERENCE_STORY,
                        location,
                        f"no variant {name}, and no plan for it",
                    )


def _list_name_errors(
    generation: Generation, case: int, names: Sequence[str], known: Set[str]
) -> Iterator[str]:
    for name in names:
        if name not in known:
            yield f"no variant {name}"
        elif not name.startswith(f"{generation}/"):
            yield f"{name} is not a variant of {generation}"
    # Only the first one must belong to the case: after 5g/11a, the story
    # plays 5g/1b again (D.4).
    first = names[0]
    if first in known and first[:-1] != f"{generation}/{case}":
        yield f"the first variant of case {case} is {first}"


def list_story_state_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return places where the UE changes its state without a stage."""
    variants = content.map_variants()
    for file in content.list_files(StoryFile):
        for generation in _GENERATIONS:
            yield from _check_journey(file, generation, variants)


def _check_journey(
    file: ContentFile[StoryFile],
    generation: Generation,
    variants: dict[str, ContentFile[ScenarioVariant]],
) -> Iterator[ContentIssue]:
    """Follow the UE from `after` of a variant to `before` of the next one."""
    previous: ScenarioVariant | None = None
    for index, name in _list_played_variants(file.model, generation):
        current = variants[name].model
        difference = _describe_jump(previous, current) if previous else None
        if difference is not None:
            yield file.report(
                ContentRule.MEANING_STORY, ("journey", index), difference
            )
        previous = current


def _list_played_variants(
    story: StoryFile, generation: Generation
) -> Iterator[tuple[int, str]]:
    """Return the variants in the order of the story.

    A stage without `variants` plays again the ones of its case.
    """
    shown: dict[int, tuple[str, ...]] = {}
    for index, stage in enumerate(story.journey):
        if stage.variants is not None:
            shown[stage.case] = stage.variants.get(generation, ())
        for name in shown[stage.case]:
            yield index, name


def _describe_jump(
    previous: ScenarioVariant, current: ScenarioVariant
) -> str | None:
    after = previous.after.list_values()
    before = current.before.list_values()
    names = [
        name
        for name in sorted(after.keys() | before.keys())
        if after.get(name) != before.get(name)
    ]
    if not names:
        return None
    changes = ", ".join(
        f"{name} from {after.get(name, 'no value')} "
        f"to {before.get(name, 'no value')}"
        for name in names
    )
    return (
        f"the story jumps between {previous.variant} and {current.variant}: "
        f"{changes}"
    )


def list_state_change_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return variants that are not an edge of the graph of states (D.2.3)."""
    states = content.get_model(StatesFile)
    if states is None:
        return
    excused = {
        item.variant
        for file in content.list_files(StoryFile)
        for item in file.model.exceptions
    }
    variants = content.map_variants()
    for generation in _GENERATIONS:
        for name in variants.keys() - excused:
            if name.startswith(f"{generation}/"):
                yield from _check_change(variants[name], generation, states)


def _check_change(
    file: ContentFile[ScenarioVariant],
    generation: Generation,
    states: StatesFile,
) -> Iterator[ContentIssue]:
    case = int(file.model.variant[len(generation) + 1 : -1])
    before = _find_state(states, generation, file.model.before)
    after = _find_state(states, generation, file.model.after)
    if (before, after) in _CHANGES[case] | _INACTIVE_CHANGES.get(case, set()):
        return
    message = (
        f"case {case} does not go from {before} to {after}: correct the "
        "states, or give a reason in the exceptions of the story"
    )
    yield file.report(ContentRule.MEANING_STORY, ("after",), message)


def _find_state(
    states: StatesFile, generation: Generation, values: UEState
) -> str:
    """Return the key of the state that the map shows for these values."""
    given = values.list_values().items()
    for key, state in states.states.items():
        shown = state.when.get(generation)
        if shown is not None and shown.list_values().items() <= given:
            return key
    return "a state that states.yaml does not have"
