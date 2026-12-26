"""Fourth layer of table D1-8: a published step keeps its meaning."""

from collections.abc import Iterator, Mapping

from psim_core.authoring.content_issue import ContentIssue, ContentRule
from psim_core.authoring.content_set import ContentSet, list_steps
from psim_core.model.scenario import (
    BuiltVariant,
    MessageStep,
    ScenarioVariant,
    Step,
)


def list_stability_issues(
    content: ContentSet, previous: Mapping[str, BuiltVariant]
) -> Iterator[ContentIssue]:
    """Return each step whose ID had another meaning in the last build."""
    old_steps = {
        f"{variant.variant}/{screen.key}/{step.id}": step
        for variant in previous.values()
        for screen in variant.screens
        for step in screen.steps
    }
    for file in content.list_files(ScenarioVariant):
        for placed in list_steps(file):
            old = old_steps.get(placed.step_id)
            if old is None:
                continue
            before, now = _describe(old), _describe(placed.step)
            if before != now:
                message = f"this ID was {before} and is now {now}, use a new ID"
                yield placed.report(ContentRule.STABILITY_STEP, "id", message)


def _describe(step: Step) -> str:
    names = (
        step.match.list_message_types()
        if isinstance(step, MessageStep) and step.match is not None
        else []
    )
    return " ".join([step.kind, *sorted(names)])
