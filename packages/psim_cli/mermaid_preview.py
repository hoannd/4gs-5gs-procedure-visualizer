"""Draw a variant as Mermaid, so an author can look at it before a build.

This is not the renderer of the product (AD-11). GitHub and most editors show
Mermaid, so the preview needs no other program.
"""

from collections.abc import Iterator
from typing import assert_never

from psim_core.model.content_values import DEFAULT_LANGUAGE
from psim_core.model.scenario import (
    ActionStep,
    BuiltScreen,
    BuiltVariant,
    MessageStep,
    NoteStep,
    StateStep,
    Step,
    TimerStep,
    TunnelStep,
)


def render_variant(variant: BuiltVariant) -> str:
    """Return a Markdown text with one diagram for each screen."""
    lines = [
        f"# {variant.variant} {variant.title[DEFAULT_LANGUAGE]}",
        "",
        variant.summary[DEFAULT_LANGUAGE],
        "",
    ]
    for screen in variant.screens:
        lines += [
            f"## {screen.key}: {screen.title[DEFAULT_LANGUAGE]}",
            "",
            "```mermaid",
            "sequenceDiagram",
            *(f"  {line}" for line in _draw_screen(variant, screen)),
            "```",
            "",
        ]
    lines += [
        "A dashed arrow is an optional message. "
        "The sign (-) means that no trace contains the message.",
    ]
    return "\n".join(lines) + "\n"


def _draw_screen(variant: BuiltVariant, screen: BuiltScreen) -> Iterator[str]:
    # Mermaid reserves some words, such as `end`, so the names are numbers.
    names = {
        lifeline.key: f"p{index}"
        for index, lifeline in enumerate(screen.lifelines)
    }
    for lifeline in screen.lifelines:
        yield f"participant {names[lifeline.key]} as {_clean(lifeline.label)}"
    ends = (names[screen.lifelines[0].key], names[screen.lifelines[-1].key])
    everywhere = f"Note over {','.join(ends)}"
    titles = {
        phase.from_: phase.title[DEFAULT_LANGUAGE] for phase in screen.phases
    }
    if screen is variant.screens[0]:
        yield f"{everywhere}: before {_join(variant.before.list_values())}"
    for step in screen.steps:
        if step.id in titles:
            yield f"{everywhere}: [ {_clean(titles[step.id])} ]"
        yield _draw_step(step, names)
    if screen is variant.screens[-1]:
        yield f"{everywhere}: after {_join(variant.after.list_values())}"


def _draw_step(step: Step, names: dict[str, str]) -> str:
    label = f"{step.id} {_clean(step.label[DEFAULT_LANGUAGE])}"
    match step:
        case MessageStep():
            arrow = "-->>" if step.optional else "->>"
            sign = "" if step.observable else " (-)"
            ends = f"{names[step.from_]}{arrow}{names[step.to]}"
            return f"{ends}: {label} [{_clean(step.interface)}]{sign}"
        case ActionStep():
            return f"Note over {names[step.at]}: {label}"
        case TimerStep():
            event = f"{_clean(step.timer)} {step.event}"
            return f"Note over {names[step.at]}: {label} ({event})"
        case StateStep():
            values = _join(step.set.list_values())
            return f"Note over {names[step.at]}: {label} ({values})"
        case NoteStep():
            return _draw_note([names[key] for key in step.over], label)
        case TunnelStep():
            event = f"{_clean(step.name)} {step.event}"
            ends_of_tunnel = [names[key] for key in step.between]
            return _draw_note(ends_of_tunnel, f"{label} ({event})")
        case _:
            assert_never(step)


def _draw_note(over: list[str], text: str) -> str:
    # Mermaid takes one or two names. The names sort from left to right.
    order = sorted(set(over), key=lambda name: int(name[1:]))
    ends = order if len(order) == 1 else [order[0], order[-1]]
    return f"Note over {','.join(ends)}: {text}"


def _join(values: dict[str, str]) -> str:
    return ", ".join(values.values())


def _clean(text: str) -> str:
    """Write the signs that have a meaning in Mermaid as codes."""
    codes = {"#": "#35;", ";": "#59;", "<": "#lt;", ">": "#gt;"}
    return "".join(codes.get(sign, sign) for sign in " ".join(text.split()))
